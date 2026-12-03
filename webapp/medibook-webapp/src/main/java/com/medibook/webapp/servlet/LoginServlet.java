package com.medibook.webapp.servlet;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.medibook.webapp.util.ConfigUtil;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

@WebServlet(name = "LoginServlet", urlPatterns = {"/login", "/LoginServlet"})
public class LoginServlet extends HttpServlet {

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();
    private static final Gson GSON = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/login.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

        String email = trimOrEmpty(request.getParameter("email"));
        String password = request.getParameter("password") != null ? request.getParameter("password") : "";

        request.setAttribute("email", email);

        if (email.isEmpty() || password.isEmpty()) {
            request.setAttribute("errorMessage", "Please enter both your email and password.");
            request.getRequestDispatcher("/login.jsp").forward(request, response);
            return;
        }

        String baseUrl = ConfigUtil.get("patient.service.url", "http://localhost:5004").replaceAll("/+$", "");
        String endpoint = baseUrl + "/patients/login";

        JsonObject payload = new JsonObject();
        payload.addProperty("email", email);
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
                String patientId = extractPatientId(httpResponse.body());
                HttpSession session = request.getSession(true);
                session.setAttribute("patient_id", (patientId != null && !patientId.isEmpty()) ? patientId : email);
                session.setAttribute("patient_email", email);
                response.sendRedirect(request.getContextPath() + "/index");
                return;
            }

            String friendlyError = extractFriendlyError(httpResponse.body(), status);
            request.setAttribute("errorMessage", friendlyError);
            request.getRequestDispatcher("/login.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            request.setAttribute("errorMessage", "Sign-in was interrupted. Please try again.");
            request.getRequestDispatcher("/login.jsp").forward(request, response);
        } catch (Exception e) {
            request.setAttribute("errorMessage", "Unable to reach the patient service right now. Please try again later.");
            request.getRequestDispatcher("/login.jsp").forward(request, response);
        }
    }

    private String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }

    private String extractPatientId(String body) {
        if (body == null || body.isBlank()) {
            return null;
        }
        try {
            JsonElement rootEl = GSON.fromJson(body, JsonElement.class);
            if (rootEl != null && rootEl.isJsonObject()) {
                JsonObject obj = rootEl.getAsJsonObject();
                String id = readIdFromObject(obj);
                if (id != null) {
                    return id;
                }
                if (obj.has("patient") && obj.get("patient").isJsonObject()) {
                    id = readIdFromObject(obj.getAsJsonObject("patient"));
                    if (id != null) {
                        return id;
                    }
                }
                if (obj.has("data") && obj.get("data").isJsonObject()) {
                    id = readIdFromObject(obj.getAsJsonObject("data"));
                    if (id != null) {
                        return id;
                    }
                }
            }
        } catch (Exception ignored) {
        }
        return null;
    }

    private String readIdFromObject(JsonObject obj) {
        String[] keys = {"patient_id", "patientId", "id", "user_id"};
        for (String key : keys) {
            if (obj.has(key) && !obj.get(key).isJsonNull()) {
                String val = obj.get(key).getAsString().trim();
                if (!val.isEmpty()) {
                    return val;
                }
            }
        }
        return null;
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
        if (status == 401 || status == 403) {
            return "Invalid email or password.";
        }
        if (status == 404) {
            return "Patient account not found.";
        }
        return "Sign-in could not be completed (status " + status + "). Please try again.";
    }
}