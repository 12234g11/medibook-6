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
import java.util.Locale;

@WebServlet(name = "QuoteServlet", urlPatterns = {"/book", "/quote", "/QuoteServlet"})
public class QuoteServlet extends HttpServlet {

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();
    private static final Gson GSON = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        handleQuote(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        handleQuote(request, response);
    }

    private void handleQuote(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Object sessionPatientObj = (session != null) ? session.getAttribute("patient_id") : null;
        if (sessionPatientObj == null || sessionPatientObj.toString().trim().isEmpty()) {
            response.sendRedirect(request.getContextPath() + "/login");
            return;
        }

        String patientIdStr = trimOrEmpty(request.getParameter("patient_id"));
        if (patientIdStr.isEmpty()) {
            patientIdStr = sessionPatientObj.toString().trim();
        }

        String doctorIdStr = trimOrEmpty(request.getParameter("doctor_id"));
        String slotIdStr = trimOrEmpty(request.getParameter("slot_id"));
        String doctorName = trimOrEmpty(request.getParameter("doctor_name"));
        String room = trimOrEmpty(request.getParameter("room"));
        String slotDate = trimOrEmpty(request.getParameter("slot_date"));
        String startTime = trimOrEmpty(request.getParameter("start_time"));
        String reason = trimOrEmpty(request.getParameter("reason"));

        request.setAttribute("patientId", patientIdStr);
        request.setAttribute("doctorId", doctorIdStr);
        request.setAttribute("slotId", slotIdStr);
        request.setAttribute("doctorName", doctorName);
        request.setAttribute("room", room);
        request.setAttribute("slotDate", slotDate);
        request.setAttribute("startTime", startTime);
        request.setAttribute("reason", reason);

        int patientId;
        int doctorId;
        try {
            patientId = Integer.parseInt(patientIdStr);
            doctorId = Integer.parseInt(doctorIdStr);
            if (patientId <= 0 || doctorId <= 0) {
                throw new NumberFormatException("ID must be positive");
            }
        } catch (NumberFormatException ex) {
            request.setAttribute("errorMessage", "Invalid patient or doctor selection. Please choose a slot again.");
            request.getRequestDispatcher("/book.jsp").forward(request, response);
            return;
        }

        String billingRaw = ConfigUtil.get("billing.service.url");
        String billingBase = ((billingRaw == null || billingRaw.isBlank())
        ? "http://localhost:5003"
        : billingRaw.trim()).replaceAll("/+$", "");

        String apptRaw = ConfigUtil.get("appointment.service.url");
        String apptBase = ((apptRaw == null || apptRaw.isBlank())
        ? "http://localhost:5001"
        : apptRaw.trim()).replaceAll("/+$", "");
        String quoteUrl = billingBase + "/api/billing/quote";

        JsonObject bodyJson = new JsonObject();
        bodyJson.addProperty("patient_id", patientId);
        bodyJson.addProperty("doctor_id", doctorId);

        try {
            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(quoteUrl))
                    .timeout(Duration.ofSeconds(5))
                    .header("Content-Type", "application/json; charset=UTF-8")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(bodyJson), StandardCharsets.UTF_8))
                    .build();

            HttpResponse<String> httpResponse = HTTP_CLIENT.send(
                    httpRequest, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            int status = httpResponse.statusCode();

            if (status >= 200 && status < 300) {
                JsonObject qObj = parseObject(httpResponse.body());
                request.setAttribute("consultationFee", formatMoney(qObj, "consultation_fee"));
                request.setAttribute("loyaltyDiscount", formatMoney(qObj, "loyalty_discount"));
                request.setAttribute("insurancePlan", getStringOrDefault(qObj, "insurance_plan", "None"));
                request.setAttribute("insuranceCovered", formatMoney(qObj, "insurance_covered"));
                request.setAttribute("bookingFee", formatMoney(qObj, "booking_fee"));
                request.setAttribute("totalAmount", formatMoney(qObj, "total"));
                request.setAttribute("quoteReady", Boolean.TRUE);
                request.getRequestDispatcher("/book.jsp").forward(request, response);
                return;
            }

            request.setAttribute("errorMessage", extractServiceError(httpResponse.body(), status));
            request.getRequestDispatcher("/book.jsp").forward(request, response);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            request.setAttribute("errorMessage", "This service is temporarily unavailable, please try again");
            request.getRequestDispatcher("/book.jsp").forward(request, response);
        } catch (Exception ex) {
            request.setAttribute("errorMessage", "This service is temporarily unavailable, please try again");
            request.getRequestDispatcher("/book.jsp").forward(request, response);
        }
    }

    private JsonObject parseObject(String body) {
        if (body == null || body.isBlank()) {
            return new JsonObject();
        }
        JsonElement el = GSON.fromJson(body, JsonElement.class);
        if (el != null && el.isJsonObject()) {
            JsonObject obj = el.getAsJsonObject();
            if (obj.has("quote") && obj.get("quote").isJsonObject()) {
                return obj.getAsJsonObject("quote");
            }
            if (obj.has("data") && obj.get("data").isJsonObject()) {
                return obj.getAsJsonObject("data");
            }
            return obj;
        }
        return new JsonObject();
    }

    private String formatMoney(JsonObject obj, String key) {
        double val = 0.0;
        if (obj != null && obj.has(key) && !obj.get(key).isJsonNull()) {
            JsonElement el = obj.get(key);
            if (el.isJsonPrimitive()) {
                if (el.getAsJsonPrimitive().isNumber()) {
                    val = el.getAsDouble();
                } else {
                    try {
                        val = Double.parseDouble(el.getAsString().trim());
                    } catch (NumberFormatException ignored) {
                    }
                }
            }
        }
        return String.format(Locale.US, "%.2f EGP", val);
    }

    private String getStringOrDefault(JsonObject obj, String key, String fallback) {
        if (obj != null && obj.has(key) && !obj.get(key).isJsonNull()) {
            String s = obj.get(key).getAsString().trim();
            if (!s.isEmpty()) {
                return s;
            }
        }
        return fallback;
    }

    private String extractServiceError(String body, int status) {
        if (body != null && !body.isBlank()) {
            try {
                JsonElement rootEl = GSON.fromJson(body, JsonElement.class);
                if (rootEl != null && rootEl.isJsonObject()) {
                    JsonObject root = rootEl.getAsJsonObject();
                    if (root.has("error")) {
                        JsonElement errEl = root.get("error");
                        if (errEl.isJsonObject()) {
                            JsonObject errObj = errEl.getAsJsonObject();
                            if (errObj.has("message") && !errObj.get("message").isJsonNull()) {
                                return errObj.get("message").getAsString();
                            }
                        } else if (errEl.isJsonPrimitive()) {
                            return errEl.getAsString();
                        }
                    }
                    if (root.has("message") && !root.get("message").isJsonNull()) {
                        return root.get("message").getAsString();
                    }
                }
            } catch (Exception ignored) {
            }
        }
        return "Unable to load price breakdown (status " + status + "). Please try again.";
    }

    private String trimOrEmpty(String s) {
        return s == null ? "" : s.trim();
    }
}