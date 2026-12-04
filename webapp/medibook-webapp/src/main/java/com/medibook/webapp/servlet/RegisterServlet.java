package com.medibook.webapp.servlet;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.medibook.webapp.util.ConfigUtil;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

@WebServlet(name = "RegisterServlet", urlPatterns = {"/register", "/RegisterServlet"})
public class RegisterServlet extends HttpServlet {

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();
    private static final Gson GSON = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/register.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

        String fullName = trimOrEmpty(request.getParameter("full_name"));
        String email = trimOrEmpty(request.getParameter("email"));
        String phone = trimOrEmpty(request.getParameter("phone"));
        String password = request.getParameter("password") != null ? request.getParameter("password") : "";

        request.setAttribute("full_name", fullName);
        request.setAttribute("email", email);
        request.setAttribute("phone", phone);

        if (fullName.isEmpty() || email.isEmpty() || password.isEmpty()) {
            request.setAttribute("errorMessage", "Please fill in your full name, email, and password.");
            request.getRequestDispatcher("/register.jsp").forward(request, response);
            return;
        }

        String baseUrl = ConfigUtil.get("patient.service.url", "http://localhost:5004").replaceAll("/+$", "");
        String endpoint = baseUrl + "/patients/register";

        JsonObject payload = new JsonObject();
        payload.addProperty("full_name", fullName);
        payload.addProperty("email", email);
        payload.addProperty("phone", phone);
        payload.addProperty("password", password);
        payload.addProperty("team_number", ConfigUtil.getTeamNumber());

        try {
            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(endpoint))
                    .timeout(Duration.ofSeconds(15))
                    .header("Content-Type", "application/json; charset=UTF-8")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(payload), StandardCharsets.UTF_8))
                    .build();

            HttpResponse<String> httpResponse = HTTP_CLIENT.send(httpRequest, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            int status = httpResponse.statusCode();

            if (status >= 200 && status < 300) {
                response.sendRedirect(request.getContextPath() + "/login.jsp?registered=1");
                return;
            }

            String friendlyError = extractFriendlyError(httpResponse.body(), status);
            request.setAttribute("errorMessage", friendlyError);
            request.getRequestDispatcher("/register.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            request.setAttribute("errorMessage", "Registration was interrupted. Please try again.");
            request.getRequestDispatcher("/register.jsp").forward(request, response);
        } catch (Exception e) {
            request.setAttribute("errorMessage", "Unable to reach the patient service right now. Please try again later.");
            request.getRequestDispatcher("/register.jsp").forward(request, response);
        }
    }

    private String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }

    private String extractFriendlyError(String body, int status) {
        if (body != null && !body.isBlank()) {
            try {
                JsonObject obj = GSON.fromJson(body, JsonObject.class);
                if (obj != null) {
                    if (obj.has("message") && !obj.get("message").isJsonNull()) {
                        return obj.get("message").getAsString();
                    }
                    if (obj.has("error") && !obj.get("error").isJsonNull()) {
                        return obj.get("error").getAsString();
                    }
                }
            } catch (Exception ignored) {
            }
        }
        if (status == 409) {
            return "An account with this email already exists.";
        }
        if (status == 400 || status == 422) {
            return "Please check your registration details and try again.";
        }
        return "Registration could not be completed (status " + status + "). Please try again.";
    }
}