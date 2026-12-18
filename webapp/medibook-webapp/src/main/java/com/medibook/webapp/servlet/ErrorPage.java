package com.medibook.webapp.servlet;

import com.medibook.webapp.util.ApiException;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

/** Sends a failed backend call to error.jsp. */
final class ErrorPage {

    private ErrorPage() {
    }

    static void show(HttpServletRequest request, HttpServletResponse response,
            ApiException error, String backPath) throws ServletException, IOException {
        response.setStatus(error.getStatus());
        request.setAttribute("errorMessage", error.getMessage());
        request.setAttribute("backPath", backPath);
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }
}
