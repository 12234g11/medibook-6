package com.medibook.webapp.servlet;

import com.medibook.webapp.util.ApiClient;
import com.medibook.webapp.util.ApiException;
import com.medibook.webapp.util.ConfigUtil;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

/** "Mark completed" on the doctor dashboard: Appointment service complete (section 6.3). */
@WebServlet(name = "CompleteServlet", urlPatterns = {"/complete-appointment"})
public class CompleteServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String appointmentId = request.getParameter("appointment_id");
        String doctorId = request.getParameter("doctor_id");
        String date = request.getParameter("date");

        if (!positiveId(appointmentId) || !positiveId(doctorId)
                || date == null || !date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Select a valid appointment, doctor and date."),
                    "/doctor-dashboard");
            return;
        }

        String url = ConfigUtil.serviceUrl("appointment.service.url")
                + "/api/appointments/" + appointmentId + "/complete";

        try {
            ApiClient.putObject(url);
            response.sendRedirect(request.getContextPath() + "/doctor-dashboard?doctor_id="
                    + doctorId + "&date=" + date + "&completed=1");
        } catch (ApiException e) {
            ErrorPage.show(request, response, e,
                    "/doctor-dashboard?doctor_id=" + doctorId + "&date=" + date);
        }
    }

    private static boolean positiveId(String value) {
        return value != null && value.matches("[1-9][0-9]{0,8}");
    }
}
