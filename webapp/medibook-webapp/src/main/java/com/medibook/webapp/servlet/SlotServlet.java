package com.medibook.webapp.servlet;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.medibook.webapp.util.ApiClient;
import com.medibook.webapp.util.ApiException;
import com.medibook.webapp.util.ConfigUtil;
import com.medibook.webapp.util.View;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Shows the available slots of one doctor, grouped by date. */
@WebServlet(name = "SlotServlet", urlPatterns = {"/slots"})
public class SlotServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String doctorId = request.getParameter("doctor_id");

        if (doctorId == null || !doctorId.matches("[1-9][0-9]{0,8}")) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Please select a doctor from the list."), "/index");
            return;
        }

        String url = ConfigUtil.serviceUrl("doctor.service.url") + "/api/doctors/" + doctorId;

        try {
            JsonObject doctor = ApiClient.getObject(url);
            JsonArray slots = ApiClient.getArray(url + "/slots");

            // Keep slots grouped by date in the order returned by the service.
            Map<String, List> slotsByDate = new LinkedHashMap<>();
            for (JsonElement element : slots) {
                if (element == null || !element.isJsonObject()) {
                    continue;
                }
                JsonObject slot = element.getAsJsonObject();
                if (isBooked(slot)) {
                    continue;
                }

                Map<String, String> normalized = normalizeSlot(slot);
                String dateKey = normalized.get("slot_date");
                slotsByDate.computeIfAbsent(dateKey, key -> new ArrayList<>())
                        .add(normalized);
            }

            request.setAttribute("doctorId", doctorId);
            request.setAttribute("doctorName", View.text(doctor, "name"));
            request.setAttribute("doctorSpecialty", View.text(doctor, "specialty"));
            request.setAttribute("doctorRoom", View.text(doctor, "room"));
            request.setAttribute("doctorFee", View.money(doctor, "consultation_fee"));
            request.setAttribute("slotsByDate", slotsByDate);
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/index");
        }
    }

    private boolean isBooked(JsonObject obj) {
        if (obj.has("is_booked") && !obj.get("is_booked").isJsonNull()) {
            try {
                if (obj.get("is_booked").getAsBoolean()) {
                    return true;
                }
            } catch (Exception ignored) {
            }
        }
        if (obj.has("booked") && !obj.get("booked").isJsonNull()) {
            try {
                if (obj.get("booked").getAsBoolean()) {
                    return true;
                }
            } catch (Exception ignored) {
            }
        }
        String status = firstNonEmpty(obj, "status", "state").toLowerCase();
        return "booked".equals(status) || "reserved".equals(status) || "unavailable".equals(status);
    }

    private Map<String, String> normalizeSlot(JsonObject obj) {
        Map<String, String> map = new LinkedHashMap<>();

        String slotId = firstNonEmpty(obj, "slot_id", "slotId", "id");
        String date = firstNonEmpty(obj, "slot_date", "slotDate", "date", "day");
        String startTime = firstNonEmpty(obj, "start_time", "startTime", "time", "slot_time", "slotTime");
        String endTime = firstNonEmpty(obj, "end_time", "endTime");

        if (date.isEmpty() && startTime.contains("T")) {
            String[] parts = startTime.split("T", 2);
            date = parts[0];
            startTime = parts[1].replace("Z", "");
        } else if (date.isEmpty() && startTime.contains(" ")) {
            String[] parts = startTime.trim().split("\\s+", 2);
            date = parts[0];
            startTime = parts[1];
        }

        if (date.isEmpty()) {
            date = "Unspecified Date";
        }

        String timeLabel = startTime.isEmpty() ? "Available Slot"
                : (endTime.isEmpty() ? startTime : startTime + " - " + endTime);

        map.put("id", slotId);
        map.put("slot_id", slotId);
        map.put("slot_date", date);
        map.put("start_time", startTime);
        map.put("timeLabel", timeLabel);
        return map;
    }

    private String firstNonEmpty(JsonObject obj, String... keys) {
        if (obj == null) {
            return "";
        }
        for (String key : keys) {
            if (obj.has(key) && !obj.get(key).isJsonNull()) {
                String val = obj.get(key).getAsString().trim();
                if (!val.isEmpty()) {
                    return val;
                }
            }
        }
        return "";
    }
}