package com.medibook.webapp.servlet;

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

/** Shows the selected doctor/slot and asks Billing for a price quote. */
@WebServlet(name = "QuoteServlet", urlPatterns = {"/quote"})
public class QuoteServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;
    private static final String ID_PATTERN = "[1-9][0-9]{0,8}";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String doctorId = request.getParameter("doctor_id");
        String slotId = request.getParameter("slot_id");

        if (!validId(doctorId) || !validId(slotId)) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Please select a valid doctor and appointment slot."),
                    "/index");
            return;
        }

        try {
            loadSelection(request, doctorId, slotId);
            request.setAttribute("reason", "");
            request.setAttribute("quoteReady", Boolean.FALSE);
            request.getRequestDispatcher("/book.jsp").forward(request, response);
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/slots?doctor_id=" + doctorId);
        }
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

        String doctorId = request.getParameter("doctor_id");
        String slotId = request.getParameter("slot_id");
        String reason = request.getParameter("reason");
        reason = reason == null ? "" : reason.trim();

        if (!validId(doctorId) || !validId(slotId)) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Please select a valid doctor and appointment slot."),
                    "/index");
            return;
        }

        if (reason.isEmpty() || reason.length() > 255) {
            request.setAttribute("errorMessage",
                    "Please enter the reason for your visit (up to 255 characters).");
            try {
                loadSelection(request, doctorId, slotId);
                request.setAttribute("reason", reason);
                request.setAttribute("quoteReady", Boolean.FALSE);
                request.getRequestDispatcher("/book.jsp").forward(request, response);
            } catch (ApiException e) {
                ErrorPage.show(request, response, e, "/slots?doctor_id=" + doctorId);
            }
            return;
        }

        HttpSession session = request.getSession(false);
        Object patientIdValue = session == null ? null : session.getAttribute("patient_id");
        if (patientIdValue == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        try {
            // Re-check the slot immediately before requesting the quote.
            loadSelection(request, doctorId, slotId);

            JsonObject payload = new JsonObject();
            payload.addProperty("patient_id", Integer.parseInt(patientIdValue.toString()));
            payload.addProperty("doctor_id", Integer.parseInt(doctorId));

            String billingUrl = ConfigUtil.serviceUrl("billing.service.url");
            JsonObject quote = ApiClient.postObject(
                    billingUrl + "/api/billing/quote", payload);

            request.setAttribute("reason", reason);
            request.setAttribute("quote", quote);
            request.setAttribute("quoteReady", Boolean.TRUE);
            request.getRequestDispatcher("/book.jsp").forward(request, response);
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/slots?doctor_id=" + doctorId);
        } catch (NumberFormatException e) {
            ErrorPage.show(request, response,
                    new ApiException(400, "Your login session is invalid. Please sign in again."),
                    "/login");
        }
    }

    /** Loads doctor and slot details from the Doctor & Schedule Service. */
    private void loadSelection(HttpServletRequest request, String doctorId, String slotId)
            throws ApiException {
        String doctorBaseUrl = ConfigUtil.serviceUrl("doctor.service.url");
        JsonObject doctor = ApiClient.getObject(
                doctorBaseUrl + "/api/doctors/" + doctorId);
        JsonObject slot = ApiClient.getObject(
                doctorBaseUrl + "/api/slots/" + slotId);

        if (!doctorId.equals(View.text(slot, "doctor_id"))) {
            throw new ApiException(400, "The selected slot does not belong to this doctor.");
        }
        if (!"AVAILABLE".equalsIgnoreCase(View.text(slot, "status"))) {
            throw new ApiException(409, "This appointment slot is no longer available. Please select another slot.");
        }

        request.setAttribute("doctorId", doctorId);
        request.setAttribute("slotId", slotId);
        request.setAttribute("doctorName", View.text(doctor, "name"));
        request.setAttribute("doctorSpecialty", View.text(doctor, "specialty"));
        request.setAttribute("doctorRoom", View.text(doctor, "room"));
        request.setAttribute("doctorFee", View.money(doctor, "consultation_fee"));
        request.setAttribute("slotDate", View.text(slot, "slot_date"));
        request.setAttribute("slotTime", View.text(slot, "start_time"));
    }

    private boolean validId(String value) {
        return value != null && value.matches(ID_PATTERN);
    }
}
