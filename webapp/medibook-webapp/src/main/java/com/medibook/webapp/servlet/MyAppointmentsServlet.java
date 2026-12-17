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
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet(name = "MyAppointmentsServlet", urlPatterns = {"/my-appointments"})
public class MyAppointmentsServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Object patientIdObj = session == null ? null : session.getAttribute("patient_id");
        if (patientIdObj == null || !positiveId(patientIdObj.toString())) {
            response.sendRedirect(request.getContextPath() + "/login");
            return;
        }

        String patientId = patientIdObj.toString();
        String url = ConfigUtil.serviceUrl("patient.service.url")
                + "/api/patients/" + patientId + "/appointments";

        try {
            JsonObject reply = ApiClient.getObject(url);
            JsonArray rawAppointments = reply.has("appointments") && reply.get("appointments").isJsonArray()
                    ? reply.getAsJsonArray("appointments")
                    : new JsonArray();

            List<Map<String, String>> appointments = new ArrayList<>();
            for (JsonElement element : rawAppointments) {
                if (!element.isJsonObject()) {
                    continue;
                }
                JsonObject appt = element.getAsJsonObject();
                Map<String, String> row = new LinkedHashMap<>();
                row.put("appointment_id", View.text(appt, "appointment_id"));
                row.put("doctor_id", View.text(appt, "doctor_id"));
                row.put("doctor_name", extractNestedOrFlat(appt, "doctor", "name", "doctor_name"));
                row.put("room", extractNestedOrFlat(appt, "doctor", "room", "room"));
                row.put("slot_id", View.text(appt, "slot_id"));
                row.put("slot_date", extractNestedOrFlat(appt, "slot", "slot_date", "slot_date"));
                row.put("start_time", extractNestedOrFlat(appt, "slot", "start_time", "start_time"));
                row.put("reason", View.text(appt, "reason"));
                row.put("status", View.text(appt, "status"));
                appointments.add(row);
            }

            request.setAttribute("appointments", appointments);
            JsonObject patient = reply.getAsJsonObject("patient");
            request.setAttribute("patientName", View.text(patient, "name"));
            request.setAttribute("completedVisits", View.text(patient, "completed_visits"));
            request.setAttribute("insurancePlan", View.text(patient, "insurance_plan_code"));
            request.getRequestDispatcher("/my-appointments.jsp").forward(request, response);
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/index");
        }
    }

    private String extractNestedOrFlat(JsonObject parent, String nestedObjKey,
            String nestedFieldKey, String flatFallbackKey) {
        if (parent.has(nestedObjKey) && parent.get(nestedObjKey).isJsonObject()) {
            String val = View.text(parent.getAsJsonObject(nestedObjKey), nestedFieldKey);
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
