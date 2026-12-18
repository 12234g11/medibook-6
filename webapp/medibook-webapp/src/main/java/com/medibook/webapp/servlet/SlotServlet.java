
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

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet(name = "SlotServlet", urlPatterns = {"/slots"})
public class SlotServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    @Override
    protected void doGet(HttpServletRequest request,
                         HttpServletResponse response)
            throws ServletException, IOException {

        String doctorId = request.getParameter("doctor_id");

        if (doctorId == null ||
            !doctorId.matches("[1-9][0-9]{0,8}")) {

            ErrorPage.show(
                request,
                response,
                new ApiException(400, "Please select a valid doctor."),
                "/index"
            );
            return;
        }

        String url = ConfigUtil.serviceUrl("doctor.service.url")
                + "/api/doctors/" + doctorId;

        try {

            JsonObject doctor = ApiClient.getObject(url);

            JsonArray slots = ApiClient.getArray(
                url + "/slots"
            );

            // Group slots by date while preserving their IDs.
            Map<String, List<Map<String, String>>> slotsByDate =
                    new LinkedHashMap<>();

            for (JsonElement element : slots) {

                JsonObject slot = element.getAsJsonObject();

                String date = View.text(slot, "slot_date");

                Map<String, String> slotInfo =
                        new LinkedHashMap<>();

                slotInfo.put(
                    "id",
                    View.text(slot, "slot_id")
                );

                slotInfo.put(
                    "time",
                    View.text(slot, "start_time")
                );

                slotsByDate.computeIfAbsent(
                    date,
                    key -> new ArrayList<>()
                ).add(slotInfo);
            }

            request.setAttribute("doctorId", doctorId);

            request.setAttribute(
                "doctorName",
                View.text(doctor, "name")
            );

            request.setAttribute(
                "doctorSpecialty",
                View.text(doctor, "specialty")
            );

            request.setAttribute(
                "doctorRoom",
                View.text(doctor, "room")
            );

            request.setAttribute(
                "doctorFee",
                View.money(doctor, "consultation_fee")
            );

            request.setAttribute(
                "slotsByDate",
                slotsByDate
            );

            request.getRequestDispatcher(
                "/slots.jsp"
            ).forward(request, response);

        } catch (ApiException e) {

            ErrorPage.show(
                request,
                response,
                e,
                "/index"
            );
        }
    }
}
