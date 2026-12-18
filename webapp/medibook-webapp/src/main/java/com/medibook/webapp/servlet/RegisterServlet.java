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
import java.io.IOException;

/** Registers a new patient through the Patient Service, which validates the fields. */
@WebServlet(name = "RegisterServlet", urlPatterns = {"/register"})
public class RegisterServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/register.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

        JsonObject payload = new JsonObject();
        payload.addProperty("name", parameter(request, "name").trim());
        payload.addProperty("email", parameter(request, "email").trim());
        payload.addProperty("phone", parameter(request, "phone").trim());
        payload.addProperty("password", parameter(request, "password"));

        // "None" in the dropdown sends no plan at all.
        String planCode = parameter(request, "insurance_plan_code").trim();
        if (!planCode.isEmpty()) {
            payload.addProperty("insurance_plan_code", planCode);
        }

        try {
            ApiClient.postObject(
                    ConfigUtil.serviceUrl("patient.service.url") + "/api/patients/register", payload);
            response.sendRedirect(request.getContextPath() + "/login.jsp?registered=1");
        } catch (ApiException e) {
            ErrorPage.show(request, response, e, "/register");
        }
    }

    private static String parameter(HttpServletRequest request, String name) {
        String value = request.getParameter(name);
        return value == null ? "" : value;
    }
}
