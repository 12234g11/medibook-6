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

/** Signs a patient in through the Patient Service and stores patient_id in the session. */
@WebServlet(name = "LoginServlet", urlPatterns = {"/login"})
public class LoginServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/login.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

        String email = request.getParameter("email");
        email = email == null ? "" : email.trim();
        String password = request.getParameter("password");

        if (email.isEmpty() || password == null || password.isEmpty()) {
            request.setAttribute("email", email);
            request.setAttribute("errorMessage", "Please enter both your email and password.");
            request.getRequestDispatcher("/login.jsp").forward(request, response);
            return;
        }

        JsonObject payload = new JsonObject();
        payload.addProperty("email", email);
        payload.addProperty("password", password);

        try {
            JsonObject patient = ApiClient.postObject(
                    ConfigUtil.serviceUrl("patient.service.url") + "/api/patients/login", payload);

            String patientId = View.text(patient, "patient_id");
            if (patientId.isEmpty()) {
                throw new ApiException(502, "The service sent a reply that could not be read.");
            }

            // Start a fresh session so an old session id cannot be reused.
            HttpSession oldSession = request.getSession(false);
            if (oldSession != null) {
                oldSession.invalidate();
            }
            HttpSession session = request.getSession(true);
            session.setAttribute("patient_id", Integer.valueOf(patientId));
            session.setAttribute("patient_name", View.text(patient, "name"));

            response.sendRedirect(request.getContextPath() + "/index");
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/login");
        }
    }
}
