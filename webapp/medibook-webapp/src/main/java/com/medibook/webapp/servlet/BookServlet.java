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

@WebServlet(name = "BookServlet", urlPatterns = {"/confirm-booking", "/book", "/BookServlet"})
public class BookServlet extends HttpServlet {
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
        String doctorId = request.getParameter("doctor_id");
        String slotId = request.getParameter("slot_id");
        String reason = request.getParameter("reason");
        if (!positiveId(doctorId) || !positiveId(slotId)
                || reason == null || reason.isBlank() || reason.length() > 255) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Select a doctor, a slot and a reason of up to 255 characters."), "/index");
            return;
        }
        JsonObject payload = new JsonObject();
        // Identity comes exclusively from the authenticated session.
        payload.addProperty("patient_id", Integer.valueOf(patientId.toString()));
        payload.addProperty("doctor_id", Integer.valueOf(doctorId));
        payload.addProperty("slot_id", Integer.valueOf(slotId));
        payload.addProperty("reason", reason.trim());
        try {
            JsonObject booking = ApiClient.postObject(
                    ConfigUtil.serviceUrl("appointment.service.url") + "/api/appointments/book", payload);
            request.setAttribute("booking", booking);
            request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
        } catch (ApiException error) {
            ErrorPage.show(request, response, error, "/slots?doctor_id=" + doctorId);
        }
    }

    private static boolean positiveId(String value) {
        return value != null && value.matches("[1-9][0-9]{0,8}");
    }
}
