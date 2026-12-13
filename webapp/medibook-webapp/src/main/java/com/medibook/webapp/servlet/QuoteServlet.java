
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

@WebServlet(name = "QuoteServlet", urlPatterns = {"/quote"})
public class QuoteServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request,
                         HttpServletResponse response)
            throws ServletException, IOException {

        String doctorId = request.getParameter("doctor_id");
        String slotId = request.getParameter("slot_id");

        if (doctorId == null ||
            !doctorId.matches("[1-9][0-9]{0,8}") ||
            slotId == null ||
            !slotId.matches("[1-9][0-9]{0,8}")) {

            ErrorPage.show(
                request,
                response,
                new ApiException(400, "Invalid doctor or slot selection."),
                "/index"
            );
            return;
        }

        HttpSession session = request.getSession(false);

        Object patientIdValue = session == null
                ? null
                : session.getAttribute("patient_id");

        if (patientIdValue == null ||
            !patientIdValue.toString().matches("[1-9][0-9]{0,8}")) {

            response.sendRedirect(
                request.getContextPath() + "/login"
            );
            return;
        }

        try {

            String doctorUrl =
                ConfigUtil.serviceUrl("doctor.service.url");

            // 1. Retrieve selected doctor.

            JsonObject doctor = ApiClient.getObject(
                doctorUrl + "/api/doctors/" + doctorId
            );

            // 2. Retrieve selected slot.

            JsonObject slot = ApiClient.getObject(
                doctorUrl + "/api/slots/" + slotId
            );

            // 3. Make sure the slot belongs to this doctor.

            if (!doctorId.equals(View.text(slot, "doctor_id"))) {

                ErrorPage.show(
                    request,
                    response,
                    new ApiException(400, "This slot does not belong to the selected doctor."),
                    "/index"
                );
                return;
            }

            // 4. Make sure the slot is still available.

            if (!"AVAILABLE".equalsIgnoreCase(
                    View.text(slot, "status"))) {

                ErrorPage.show(
                    request,
                    response,
                    new ApiException(409, "This slot is no longer available."),
                    "/slots?doctor_id=" + doctorId
                );
                return;
            }

            // 5. Request price quotation from Billing Service.

            JsonObject payload = new JsonObject();

            payload.addProperty(
                "patient_id",
                Integer.valueOf(patientIdValue.toString())
            );

            payload.addProperty(
                "doctor_id",
                Integer.valueOf(doctorId)
            );

            JsonObject quote = ApiClient.postObject(
                ConfigUtil.serviceUrl("billing.service.url")
                    + "/api/billing/quote",
                payload
            );

            // 6. Pass all information to book.jsp.

            request.setAttribute("doctor", doctor);
            request.setAttribute("slot", slot);
            request.setAttribute("quote", quote);

            request.setAttribute("doctorId", doctorId);
            request.setAttribute("slotId", slotId);

            request.getRequestDispatcher("/book.jsp")
                .forward(request, response);

        } catch (ApiException e) {

            ErrorPage.show(
                request,
                response,
                e,
                "/slots?doctor_id=" + doctorId
            );
        }
    }
}
