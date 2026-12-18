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
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet(name = "DoctorDashboardServlet", urlPatterns = {"/doctor-dashboard"})
public class DoctorDashboardServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    /** First day of the sample slots. */
    private static final String DEFAULT_DATE = "2026-12-27";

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

        String selectedDate = request.getParameter("date");

        if (selectedDate == null || selectedDate.isBlank()) {
            selectedDate = DEFAULT_DATE;
        }

        if (!selectedDate.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Enter the date as YYYY-MM-DD."),
                    "/doctor-dashboard");
            return;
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
                // F1: GET /api/appointments?doctor_id=..&date=.. on the Appointment service.
                JsonArray rawAppts = ApiClient.getArray(
                        ConfigUtil.serviceUrl("appointment.service.url")
                        + "/api/appointments?doctor_id=" + selectedDoctorId
                        + "&date=" + selectedDate);

                Map<String, String> patientNames = new HashMap<>();

                for (JsonElement el : rawAppts) {

                    if (!el.isJsonObject()) {
                        continue;
                    }

                    JsonObject appt = el.getAsJsonObject();
                    String patientId = View.text(appt, "patient_id");

                    if (!patientNames.containsKey(patientId)) {
                        patientNames.put(patientId, patientName(patientId));
                    }

                    Map<String, String> row = new LinkedHashMap<>();

                    row.put("appointment_id", View.text(appt, "appointment_id"));
                    row.put("patient_id", patientId);
                    row.put("patient_name", patientNames.get(patientId));
                    row.put("slot_id", View.text(appt, "slot_id"));
                    row.put("slot_date", View.text(appt, "slot_date"));
                    row.put("start_time", View.text(appt, "start_time"));
                    row.put("reason", View.text(appt, "reason"));
                    row.put("status", View.text(appt, "status"));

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

        request.setAttribute("selectedDate", selectedDate);

        request.setAttribute("completed",
                "1".equals(request.getParameter("completed")));

        request.getRequestDispatcher("/doctor.jsp").forward(request, response);
    }

    /** The patient's name from the Patient service; a missing patient is shown as unknown. */
    private static String patientName(String patientId) throws ApiException {
        try {
            JsonObject patient = ApiClient.getObject(
                    ConfigUtil.serviceUrl("patient.service.url")
                    + "/api/patients/" + patientId);
            return View.text(patient, "name");
        } catch (ApiException e) {
            if (e.getStatus() == 404) {
                return "Unknown patient";
            }
            throw e;
        }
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