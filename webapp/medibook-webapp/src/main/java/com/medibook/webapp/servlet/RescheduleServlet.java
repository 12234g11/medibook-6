package com.medibook.webapp.servlet;

import com.google.gson.JsonObject;
import com.medibook.webapp.util.ApiClient;
import com.medibook.webapp.util.ApiException;
import com.medibook.webapp.util.ConfigUtil;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

@WebServlet(name = "RescheduleServlet", urlPatterns = {"/reschedule-appointment"})
public class RescheduleServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        HttpSession session = request.getSession(false);
        Object patientId = session == null ? null : session.getAttribute("patient_id");
        if (patientId == null || !positiveId(patientId.toString())) {
            response.sendRedirect(request.getContextPath() + "/login");
            return;
        }

        String appointmentId = request.getParameter("appointment_id");
        String newSlotId = request.getParameter("new_slot_id");
        if (!positiveId(appointmentId) || !positiveId(newSlotId)) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Invalid appointment ID or new slot ID."),
                    "/my-appointments");
            return;
        }

        JsonObject payload = new JsonObject();
        payload.addProperty("new_slot_id", Integer.valueOf(newSlotId));

        String url = ConfigUtil.serviceUrl("appointment.service.url")
                + "/api/appointments/" + appointmentId + "/reschedule";

        try {
            ApiClient.putJsonObject(url, payload);
            response.sendRedirect(request.getContextPath() + "/my-appointments?rescheduled=1");
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/my-appointments");
        }
    }

    private static boolean positiveId(String value) {
        return value != null && value.matches("[1-9][0-9]{0,8}");
    }
}
