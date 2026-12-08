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

@WebServlet(name = "BookServlet", urlPatterns = {"/confirm-booking", "/BookServlet"})
public class BookServlet extends HttpServlet {

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();
    private static final Gson GSON = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        response.sendRedirect(request.getContextPath() + "/index");
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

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
        String reason = trimOrEmpty(request.getParameter("reason"));

        String fallbackDoctorName = trimOrEmpty(request.getParameter("doctor_name"));
        String fallbackRoom = trimOrEmpty(request.getParameter("room"));
        String fallbackDate = trimOrEmpty(request.getParameter("slot_date"));
        String fallbackTime = trimOrEmpty(request.getParameter("start_time"));

        int patientId;
        int doctorId;
        int slotId;
        try {
            patientId = Integer.parseInt(patientIdStr);
            doctorId = Integer.parseInt(doctorIdStr);
            slotId = Integer.parseInt(slotIdStr);
            if (patientId <= 0 || doctorId <= 0 || slotId <= 0) {
                throw new NumberFormatException("IDs must be positive");
            }
        } catch (NumberFormatException ex) {
            request.setAttribute("errorMessage", "Invalid booking parameters. Please select an available slot again.");
            request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
            return;
        }

        if (reason.isEmpty()) {
            reason = "General consultation";
        }

        String billingRaw = ConfigUtil.get("billing.service.url");
        String billingBase = ((billingRaw == null || billingRaw.isBlank())
        ? "http://localhost:5003"
        : billingRaw.trim()).replaceAll("/+$", "");

        String apptRaw = ConfigUtil.get("appointment.service.url");
        String apptBase = ((apptRaw == null || apptRaw.isBlank())
        ? "http://localhost:5001"
        : apptRaw.trim()).replaceAll("/+$", "");
        String bookUrl = apptBase + "/api/appointments/book";

        JsonObject payload = new JsonObject();
        payload.addProperty("patient_id", patientId);
        payload.addProperty("doctor_id", doctorId);
        payload.addProperty("slot_id", slotId);
        payload.addProperty("reason", reason);

        try {
            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(bookUrl))
                    .timeout(Duration.ofSeconds(10))
                    .header("Content-Type", "application/json; charset=UTF-8")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(payload), StandardCharsets.UTF_8))
                    .build();

            HttpResponse<String> httpResponse = HTTP_CLIENT.send(
                    httpRequest, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            int status = httpResponse.statusCode();

            if (status >= 200 && status < 300) {
                JsonObject resObj = parseRootObject(httpResponse.body());

                String appointmentId = readString(resObj, "appointment_id", "-");
                String apptStatus = readString(resObj, "status", "CONFIRMED");
                String notificationStatus = readString(resObj, "notification", "SENT");

                String doctorName = fallbackDoctorName;
                String room = fallbackRoom;
                if (resObj.has("doctor") && resObj.get("doctor").isJsonObject()) {
                    JsonObject docObj = resObj.getAsJsonObject("doctor");
                    doctorName = readString(docObj, "name", doctorName);
                    room = readString(docObj, "room", room);
                }

                String slotDate = fallbackDate;
                String startTime = fallbackTime;
                if (resObj.has("slot") && resObj.get("slot").isJsonObject()) {
                    JsonObject slotObj = resObj.getAsJsonObject("slot");
                    slotDate = readString(slotObj, "slot_date", slotDate);
                    startTime = readString(slotObj, "start_time", startTime);
                }

                String totalToPay = "0.00 EGP";
                String insuranceCovered = "0.00 EGP";
                String bookingFee = "0.00 EGP";
                if (resObj.has("invoice") && resObj.get("invoice").isJsonObject()) {
                    JsonObject invObj = resObj.getAsJsonObject("invoice");
                    totalToPay = formatMoney(invObj, "total");
                    insuranceCovered = formatMoney(invObj, "insurance_covered");
                    bookingFee = formatMoney(invObj, "booking_fee");
                }

                request.setAttribute("bookingSuccess", Boolean.TRUE);
                request.setAttribute("appointmentId", appointmentId);
                request.setAttribute("status", apptStatus);
                request.setAttribute("doctorName", doctorName.isEmpty() ? ("Doctor #" + doctorId) : doctorName);
                request.setAttribute("room", room);
                request.setAttribute("slotDate", slotDate);
                request.setAttribute("startTime", startTime);
                request.setAttribute("totalToPay", totalToPay);
                request.setAttribute("insuranceCovered", insuranceCovered);
                request.setAttribute("bookingFee", bookingFee);
                request.setAttribute("notificationStatus", notificationStatus);

                request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
                return;
            }

            request.setAttribute("errorMessage", extractServiceError(httpResponse.body(), status));
            request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            request.setAttribute("errorMessage", "This service is temporarily unavailable, please try again");
            request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
        } catch (Exception ex) {
            request.setAttribute("errorMessage", "This service is temporarily unavailable, please try again");
            request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
        }
    }

    private JsonObject parseRootObject(String body) {
        if (body == null || body.isBlank()) {
            return new JsonObject();
        }
        JsonElement el = GSON.fromJson(body, JsonElement.class);
        if (el != null && el.isJsonObject()) {
            return el.getAsJsonObject();
        }
        return new JsonObject();
    }

    private String readString(JsonObject obj, String key, String fallback) {
        if (obj != null && obj.has(key) && !obj.get(key).isJsonNull()) {
            String val = obj.get(key).getAsString().trim();
            if (!val.isEmpty()) {
                return val;
            }
        }
        return fallback;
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
        if (status == 409) {
            return "This time slot is no longer available. Please pick another slot.";
        }
        return "Booking could not be completed (status " + status + "). Please try again.";
    }

    private String trimOrEmpty(String s) {
        return s == null ? "" : s.trim();
    }
}