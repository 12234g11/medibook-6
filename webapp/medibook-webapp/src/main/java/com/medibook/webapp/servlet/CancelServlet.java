package com.medibook.webapp.servlet;

import com.google.gson.JsonObject;
import com.medibook.webapp.util.View;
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

@WebServlet(name = "CancelServlet", urlPatterns = {"/cancel-appointment"})
public class CancelServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Object patientId = session == null ? null : session.getAttribute("patient_id");
        if (patientId == null || !positiveId(patientId.toString())) {
            response.sendRedirect(request.getContextPath() + "/login");
            return;
        }

        String appointmentId = request.getParameter("appointment_id");
        if (!positiveId(appointmentId)) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Invalid appointment ID."),
                    "/my-appointments");
            return;
        }

        String url = ConfigUtil.serviceUrl("appointment.service.url")
                + "/api/appointments/" + appointmentId + "/cancel";

        try {
            JsonObject appointment = ApiClient.getObject(
                    ConfigUtil.serviceUrl("appointment.service.url") + "/api/appointments/" + appointmentId);
            if (!patientId.toString().equals(View.text(appointment, "patient_id"))) {
                throw new ApiException(404, "Appointment not found.");
            }
            if (!"CONFIRMED".equals(View.text(appointment, "status"))) {
                throw new ApiException(409, "Only confirmed appointments can be cancelled.");
            }
            ApiClient.putObject(url);
            response.sendRedirect(request.getContextPath() + "/my-appointments?cancelled=1");
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/my-appointments");
        }
    }

    private static boolean positiveId(String value) {
        return value != null && value.matches("[1-9][0-9]{0,8}");
    }
}
