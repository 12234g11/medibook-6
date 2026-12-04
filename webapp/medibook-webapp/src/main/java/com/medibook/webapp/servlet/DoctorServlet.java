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
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

@WebServlet(name = "DoctorServlet", urlPatterns = {"/index", "/doctors"})
public class DoctorServlet extends HttpServlet {

    private static final HttpClient HTTP_CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();
    private static final Gson GSON = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String selectedSpecialty = trimOrEmpty(request.getParameter("specialty"));
        request.setAttribute("selectedSpecialty", selectedSpecialty);

        String baseUrl = ConfigUtil.get("doctor.service.url", "http://localhost:5002").replaceAll("/+$", "");
        String endpoint = baseUrl + "/doctors";
        if (!selectedSpecialty.isEmpty()) {
            endpoint += "?specialty=" + URLEncoder.encode(selectedSpecialty, StandardCharsets.UTF_8);
        }

        List doctors = new ArrayList<>();
        Set<String> specialties = new LinkedHashSet<>();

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
                JsonArray arr = extractDoctorsArray(httpResponse.body());
                for (JsonElement el : arr) {
                    if (el != null && el.isJsonObject()) {
                        Map<String, String> doc = normalizeDoctor(el.getAsJsonObject());
                        String spec = doc.get("specialty");
                        if (spec != null && !spec.isEmpty()) {
                            specialties.add(spec);
                        }
                        if (matchesSpecialty(doc, selectedSpecialty)) {
                            doctors.add(doc);
                        }
                    }
                }
                request.setAttribute("doctors", doctors);
                request.setAttribute("specialties", new ArrayList<>(specialties));
            } else {
                request.setAttribute("doctors", doctors);
                request.setAttribute("specialties", new ArrayList<>(specialties));
                request.setAttribute("errorMessage", extractFriendlyError(httpResponse.body(), status));
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            request.setAttribute("doctors", doctors);
            request.setAttribute("specialties", new ArrayList<>(specialties));
            request.setAttribute("errorMessage", "Request was interrupted while loading doctors. Please try again.");
        } catch (Exception e) {
            request.setAttribute("doctors", doctors);
            request.setAttribute("specialties", new ArrayList<>(specialties));
            request.setAttribute("errorMessage", "Unable to reach the doctor service right now. Please try again later.");
        }

        request.getRequestDispatcher("/index.jsp").forward(request, response);
    }

    private boolean matchesSpecialty(Map<String, String> doc, String selectedSpecialty) {
        if (selectedSpecialty == null || selectedSpecialty.isEmpty()) {
            return true;
        }
        String docSpec = trimOrEmpty(doc.get("specialty"));
        return docSpec.equalsIgnoreCase(selectedSpecialty);
    }

    private JsonArray extractDoctorsArray(String body) {
        if (body == null || body.isBlank()) {
            return new JsonArray();
        }
        try {
            JsonElement root = GSON.fromJson(body, JsonElement.class);
            if (root == null || root.isJsonNull()) {
                return new JsonArray();
            }
            if (root.isJsonArray()) {
                return root.getAsJsonArray();
            }
            if (root.isJsonObject()) {
                JsonObject obj = root.getAsJsonObject();
                for (String key : new String[]{"doctors", "data", "items", "results"}) {
                    if (obj.has(key) && obj.get(key).isJsonArray()) {
                        return obj.getAsJsonArray(key);
                    }
                }
            }
        } catch (Exception ignored) {
        }
        return new JsonArray();
    }

    private Map<String, String> normalizeDoctor(JsonObject obj) {
        Map<String, String> map = new LinkedHashMap<>();

        String id = firstNonEmpty(obj, "doctor_id", "doctorId", "id");
        String name = firstNonEmpty(obj, "name", "full_name", "fullName", "doctor_name");
        String specialty = firstNonEmpty(obj, "specialty", "specialization", "department");
        String clinic = firstNonEmpty(obj, "clinic", "clinic_name", "clinicName", "hospital");
        String rawFee = firstNonEmpty(obj, "consultation_fee", "consultationFee", "fee", "price");

        map.put("id", id);
        map.put("name", name.isEmpty() ? "Doctor #" + id : name);
        map.put("specialty", specialty.isEmpty() ? "General" : specialty);
        map.put("clinic", clinic);
        map.put("formattedFee", formatEgpFee(rawFee));
        return map;
    }

    private String formatEgpFee(String rawFee) {
        if (rawFee == null || rawFee.isBlank()) {
            return "0.00 EGP";
        }
        String cleaned = rawFee.replaceAll("[^0-9.]", "").trim();
        if (cleaned.isEmpty()) {
            return rawFee.trim() + " EGP";
        }
        try {
            double amount = Double.parseDouble(cleaned);
            return String.format(Locale.US, "%.2f EGP", amount);
        } catch (NumberFormatException e) {
            return rawFee.trim() + " EGP";
        }
    }

    private String firstNonEmpty(JsonObject obj, String... keys) {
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
        return "Could not load doctors list (status " + status + "). Please try again.";
    }

    private String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }
}