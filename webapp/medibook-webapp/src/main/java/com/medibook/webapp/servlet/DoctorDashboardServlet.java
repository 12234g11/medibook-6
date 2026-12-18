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

@WebServlet(name = "DoctorDashboardServlet", urlPatterns = {"/doctor-dashboard"})
public class DoctorDashboardServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        List<Map<String, String>> doctors = new ArrayList<>();

        try {
            JsonArray doctorList = ApiClient.getArray(
                    ConfigUtil.serviceUrl("doctor.service.url") + "/api/doctors");

            for (JsonElement el : doctorList) {
                if (!el.isJsonObject()) {
                    continue;
                }

                JsonObject doc = el.getAsJsonObject();

                Map<String, String> row = new LinkedHashMap<>();

                row.put("doctor_id", View.text(doc, "doctor_id"));
                row.put("name", View.text(doc, "name"));
                row.put("specialty", View.text(doc, "specialty"));
                row.put("room", View.text(doc, "room"));

                doctors.add(row);
            }

        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/index");
            return;
        }

        String selectedDoctorId = request.getParameter("doctor_id");

        if ((selectedDoctorId == null || selectedDoctorId.isBlank())
                && !doctors.isEmpty()) {

            selectedDoctorId = doctors.get(0).get("doctor_id");
        }

        List<Map<String, String>> appointments = new ArrayList<>();

        String selectedDoctorName = "";
        String selectedDoctorSpecialty = "";
        String selectedDoctorRoom = "";

        if (selectedDoctorId != null && positiveId(selectedDoctorId)) {

            for (Map<String, String> d : doctors) {

                if (selectedDoctorId.equals(d.get("doctor_id"))) {

                    selectedDoctorName = d.get("name");
                    selectedDoctorSpecialty = d.get("specialty");
                    selectedDoctorRoom = d.get("room");

                    break;
                }
            }

            try {
                JsonObject payload = ApiClient.getObject(
                        ConfigUtil.serviceUrl("doctor.service.url")
                        + "/api/doctors/"
                        + selectedDoctorId
                        + "/appointments");

                JsonArray rawAppts =
                        payload.has("appointments")
                        && payload.get("appointments").isJsonArray()
                        ? payload.getAsJsonArray("appointments")
                        : new JsonArray();

                for (JsonElement el : rawAppts) {

                    if (!el.isJsonObject()) {
                        continue;
                    }

                    JsonObject appt = el.getAsJsonObject();

                    Map<String, String> row = new LinkedHashMap<>();

                    row.put("appointment_id",
                            View.text(appt, "appointment_id"));

                    row.put("patient_id",
                            View.text(appt, "patient_id"));

                    row.put("patient_name",
                            extractNestedOrFlat(
                                    appt, "patient", "name", "patient_name"));

                    row.put("slot_id",
                            View.text(appt, "slot_id"));

                    row.put("slot_date",
                            extractNestedOrFlat(
                                    appt, "slot", "slot_date", "slot_date"));

                    row.put("start_time",
                            extractNestedOrFlat(
                                    appt, "slot", "start_time", "start_time"));

                    row.put("reason",
                            View.text(appt, "reason"));

                    row.put("status",
                            View.text(appt, "status"));

                    appointments.add(row);
                }

            } catch (ApiException e) {
                ErrorPage.show(request, response, e, "/doctor-dashboard");
                return;
            }
        }

        request.setAttribute("doctors", doctors);

        request.setAttribute("selectedDoctorId",
                selectedDoctorId == null ? "" : selectedDoctorId);

        request.setAttribute("selectedDoctorName", selectedDoctorName);

        request.setAttribute("selectedDoctorSpecialty", selectedDoctorSpecialty);

        request.setAttribute("selectedDoctorRoom", selectedDoctorRoom);

        request.setAttribute("appointments", appointments);

        request.getRequestDispatcher("/doctor.jsp").forward(request, response);
    }

    private String extractNestedOrFlat(
            JsonObject parent,
            String nestedObjKey,
            String nestedFieldKey,
            String flatFallbackKey) {

        if (parent.has(nestedObjKey)
                && parent.get(nestedObjKey).isJsonObject()) {

            String val = View.text(
                    parent.getAsJsonObject(nestedObjKey),
                    nestedFieldKey);

            if (!val.isEmpty()) {
                return val;
            }
        }

        return View.text(parent, flatFallbackKey);
    }

    private static boolean positiveId(String value) {
        return value != null && value.matches("[1-9][0-9]{0,8}");
    }
}