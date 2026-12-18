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
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/** Lists doctors, with an optional specialty filter. The empty pattern is the home page. */
@WebServlet(name = "DoctorServlet", urlPatterns = {"", "/index", "/doctors"})
public class DoctorServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String specialty = request.getParameter("specialty");
        specialty = specialty == null ? "" : specialty.trim();

        String url = ConfigUtil.serviceUrl("doctor.service.url") + "/api/doctors";

        try {
            // The full list fills the dropdown, so it keeps every specialty after filtering.
            JsonArray allDoctors = ApiClient.getArray(url);
            JsonArray shownDoctors = specialty.isEmpty() ? allDoctors
                    : ApiClient.getArray(url + "?specialty="
                            + URLEncoder.encode(specialty, StandardCharsets.UTF_8));

            Set<String> specialties = new TreeSet<>();
            for (JsonElement element : allDoctors) {
                specialties.add(View.text(element.getAsJsonObject(), "specialty"));
            }

            List<Map<String, String>> doctors = new ArrayList<>();
            for (JsonElement element : shownDoctors) {
                JsonObject doctor = element.getAsJsonObject();
                Map<String, String> row = new LinkedHashMap<>();
                row.put("id", View.text(doctor, "doctor_id"));
                row.put("name", View.text(doctor, "name"));
                row.put("specialty", View.text(doctor, "specialty"));
                row.put("room", View.text(doctor, "room"));
                row.put("fee", View.money(doctor, "consultation_fee"));
                doctors.add(row);
            }

            request.setAttribute("selectedSpecialty", specialty);
            request.setAttribute("specialties", specialties);
            request.setAttribute("doctors", doctors);
            request.getRequestDispatcher("/index.jsp").forward(request, response);
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/index");
        }
    }
}
