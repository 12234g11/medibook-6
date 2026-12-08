package com.medibook.webapp.servlet;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.medibook.webapp.util.ConfigUtil;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet(name = "SlotServlet", urlPatterns = {"/slots"})
public class SlotServlet extends HttpServlet {

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();
    private static final Gson GSON = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String doctorId = trimOrEmpty(request.getParameter("doctor_id"));
        request.setAttribute("doctorId", doctorId);

        Map<String, List> slotsByDate = new LinkedHashMap<>();
        request.setAttribute("slotsByDate", slotsByDate);

        if (doctorId.isEmpty()) {
            request.setAttribute("errorMessage", "Please select a doctor first to view available slots.");
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
            return;
        }

        String baseUrl = ConfigUtil.get("doctor.service.url", "http://localhost:5002").replaceAll("/+$", "");
        String encodedId = URLEncoder.encode(doctorId, StandardCharsets.UTF_8);
        String endpoint = baseUrl + "/doctors/" + encodedId + "/slots";

        try {
            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(endpoint))
                    .timeout(Duration.ofSeconds(15))
                    .header("Accept", "application/json")
                    .GET()
                    .build();

            HttpResponse<String> httpResponse = HTTP_CLIENT.send(httpRequest, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            int status = httpResponse.statusCode();

            if (status >= 200 && status < 300) {
                JsonObject rootObj = parseRootObject(httpResponse.body());
                String doctorName = firstNonEmpty(rootObj, "doctor_name", "doctorName");
                if (!doctorName.isEmpty()) {
                    request.setAttribute("doctorName", doctorName);
                }

                JsonArray slotsArr = extractSlotsArray(httpResponse.body(), rootObj);
                for (JsonElement el : slotsArr) {
                    if (el != null && el.isJsonObject()) {
                        JsonObject slotObj = el.getAsJsonObject();
                        if (isBooked(slotObj)) {
                            continue;
                        }
                        Map<String, String> normalized = normalizeSlot(slotObj);
                        String dateKey = normalized.get("date");
                        slotsByDate.computeIfAbsent(dateKey, k -> new ArrayList<>()).add(normalized);
                    }
                }
            } else {
                request.setAttribute("errorMessage", extractFriendlyError(httpResponse.body(), status));
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            request.setAttribute("errorMessage", "Request was interrupted while loading slots. Please try again.");
        } catch (Exception e) {
            request.setAttribute("errorMessage", "Unable to reach the schedule service right now. Please try again later.");
        }

        request.getRequestDispatcher("/slots.jsp").forward(request, response);
    }

    private JsonObject parseRootObject(String body) {
        if (body == null || body.isBlank()) {
            return new JsonObject();
        }
        try {
            JsonElement root = GSON.fromJson(body, JsonElement.class);
            if (root != null && root.isJsonObject()) {
                return root.getAsJsonObject();
            }
        } catch (Exception ignored) {
        }
        return new JsonObject();
    }

    private JsonArray extractSlotsArray(String body, JsonObject rootObj) {
        if (body == null || body.isBlank()) {
            return new JsonArray();
        }
        try {
            JsonElement root = GSON.fromJson(body, JsonElement.class);
            if (root != null && root.isJsonArray()) {
                return root.getAsJsonArray();
            }
            if (rootObj != null) {
                for (String key : new String[]{"slots", "available_slots", "availableSlots", "data", "items"}) {
                    if (rootObj.has(key) && rootObj.get(key).isJsonArray()) {
                        return rootObj.getAsJsonArray(key);
                    }
                }
            }
        } catch (Exception ignored) {
        }
        return new JsonArray();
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
        String date = firstNonEmpty(obj, "date", "slot_date", "slotDate", "day");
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

        String cleanStartTime = startTime.isEmpty() ? "" : startTime;
        map.put("id", slotId);
        map.put("slot_id", slotId);
        map.put("date", date);
        map.put("start_time", cleanStartTime);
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
        if (status == 404) {
            return "Doctor or available slots not found.";
        }
        return "Could not load available slots (status " + status + "). Please try again.";
    }

    private String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }
}