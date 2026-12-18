<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>
<%@page import="java.util.Locale"%>

<%
    if (request.getAttribute("doctors") == null) {
        response.sendRedirect(request.getContextPath() + "/doctor-dashboard");
        return;
    }

    List<Map<String, String>> doctors =
            (List<Map<String, String>>) request.getAttribute("doctors");

    String selectedDoctorId =
            (String) request.getAttribute("selectedDoctorId");

    String selectedDoctorName =
            (String) request.getAttribute("selectedDoctorName");

    String selectedDoctorSpecialty =
            (String) request.getAttribute("selectedDoctorSpecialty");

    String selectedDoctorRoom =
            (String) request.getAttribute("selectedDoctorRoom");

    List<Map<String, String>> appointments =
            (List<Map<String, String>>) request.getAttribute("appointments");

    String selectedDate =
            (String) request.getAttribute("selectedDate");

    boolean justCompleted =
            Boolean.TRUE.equals(request.getAttribute("completed"));
%>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title><%= ConfigUtil.getClinicName() %> - Doctor Dashboard</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f7fa;
            margin: 0;
            padding: 28px;
            color: #1f2937;
        }

        .container {
            max-width: 1020px;
            margin: auto;
        }

        .topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #fff;
            padding: 16px 22px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 20px;
            flex-wrap: wrap;
            gap: 12px;
        }

        .topbar h2 {
            margin: 0;
        }

        .nav-links {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        a.btn, button {
            padding: 9px 14px;
            border-radius: 6px;
            font-size: 14px;
            border: 1px solid #d1d5db;
            text-decoration: none;
            cursor: pointer;
            background: #fff;
            color: #374151;
        }

        button.primary, a.btn.primary {
            background: #2563eb;
            color: #fff;
            border-color: #2563eb;
        }

        button.primary:hover, a.btn.primary:hover {
            background: #1d4ed8;
        }

        .selector-card {
            background: #fff;
            padding: 18px 22px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 20px;
        }

        .selector-form {
            display: flex;
            gap: 12px;
            align-items: center;
            flex-wrap: wrap;
        }

        select {
            padding: 9px 12px;
            border-radius: 6px;
            border: 1px solid #d1d5db;
            font-size: 14px;
            min-width: 260px;
        }

        .doc-meta {
            margin-top: 10px;
            font-size: 14px;
            color: #4b5563;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            background: #fff;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        }

        th, td {
            padding: 13px 16px;
            text-align: left;
            border-bottom: 1px solid #e5e7eb;
            font-size: 14px;
        }

        th {
            background: #f9fafb;
            font-weight: bold;
            color: #374151;
        }

        .badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: bold;
        }

        .badge-CONFIRMED {
            background: #dbeafe;
            color: #1e40af;
        }

        .badge-COMPLETED {
            background: #d1fae5;
            color: #065f46;
        }

        .badge-CANCELLED {
            background: #fee2e2;
            color: #991b1b;
        }

        .empty {
            background: #fff;
            padding: 26px;
            border-radius: 10px;
            text-align: center;
            color: #6b7280;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        }
    </style>
</head>

<body>

<div class="container">

    <div class="topbar">

        <h2>
            <%= ConfigUtil.getClinicName() %> - Doctor Dashboard
        </h2>

        <div class="nav-links">

            <a href="<%= request.getContextPath() %>/index"
               class="btn primary">
                Browse Doctors
            </a>

            <a href="<%= request.getContextPath() %>/my-appointments"
               class="btn">
                My Appointments
            </a>

        </div>
    </div>

    <div class="selector-card">

        <form method="get"
              action="<%= request.getContextPath() %>/doctor-dashboard"
              class="selector-form">

            <label for="doctor_id">
                <strong>Select Doctor:</strong>
            </label>

            <select id="doctor_id" name="doctor_id">

                <%
                    if (doctors != null) {
                        for (Map<String, String> doc : doctors) {

                            String id = doc.get("doctor_id");
                            String specialty = doc.get("specialty");

                            String label = doc.get("name")
                                    + (specialty == null || specialty.isEmpty()
                                    ? ""
                                    : " (" + specialty + ")");
                %>

                    <option value="<%= View.escape(id) %>"
                        <%= id != null && id.equals(selectedDoctorId)
                                ? "selected" : "" %>>

                        <%= View.escape(label) %>

                    </option>

                <%
                        }
                    }
                %>

            </select>

            <label for="date">
                <strong>Date:</strong>
            </label>

            <input type="date" id="date" name="date"
                   value="<%= View.escape(selectedDate) %>" required>

            <button type="submit" class="primary">
                Load Schedule
            </button>

        </form>

        <% if (selectedDoctorName != null
                && !selectedDoctorName.isEmpty()) { %>

            <div class="doc-meta">

                <strong>Doctor:</strong>
                <%= View.escape(selectedDoctorName) %>

                <% if (selectedDoctorSpecialty != null
                        && !selectedDoctorSpecialty.isEmpty()) { %>

                    | <strong>Specialty:</strong>
                    <%= View.escape(selectedDoctorSpecialty) %>

                <% } %>

                <% if (selectedDoctorRoom != null
                        && !selectedDoctorRoom.isEmpty()) { %>

                    | <strong>Room:</strong>
                    <%= View.escape(selectedDoctorRoom) %>

                <% } %>

            </div>

        <% } %>

    </div>

    <% if (justCompleted) { %>
        <div class="empty" style="color:#047857;background:#ecfdf5;margin-bottom:16px;">
            The visit was marked as completed.
        </div>
    <% } %>

    <% if (appointments == null || appointments.isEmpty()) { %>

        <div class="empty">
            No appointments found for the selected doctor on
            <%= View.escape(selectedDate) %>.
        </div>

    <% } else { %>

        <table>

            <thead>
                <tr>
                    <th>ID</th>
                    <th>Date &amp; Time</th>
                    <th>Patient</th>
                    <th>Reason</th>
                    <th>Status</th>
                    <th>Action</th>
                </tr>
            </thead>

            <tbody>

                <%
                    for (Map<String, String> appt : appointments) {

                        String status = appt.get("status");

                        String patientName = appt.get("patient_name");
                        String slotDate = appt.get("slot_date");
                        String startTime = appt.get("start_time");

                        String patientLabel =
                                patientName == null || patientName.isEmpty()
                                ? "Patient #" + appt.get("patient_id")
                                : patientName;

                        String whenLabel =
                                slotDate == null || slotDate.isEmpty()
                                ? "Slot #" + appt.get("slot_id")
                                : slotDate
                                + (startTime == null || startTime.isEmpty()
                                ? ""
                                : " " + startTime);

                        if (status == null) {
                            status = "";
                        }
                        String badgeStatus = status.toUpperCase(Locale.ROOT);
                %>

                    <tr>

                        <td>
                            #<%= View.escape(appt.get("appointment_id")) %>
                        </td>

                        <td>
                            <%= View.escape(whenLabel) %>
                        </td>

                        <td>
                            <%= View.escape(patientLabel) %>
                        </td>

                        <td>
                            <%= View.escape(appt.get("reason")) %>
                        </td>

                        <td>
                            <span class="badge badge-<%= View.escape(badgeStatus) %>">
                                <%= View.escape(status) %>
                            </span>
                        </td>

                        <td>
                            <% if ("CONFIRMED".equals(status)) { %>
                                <form method="post"
                                      action="<%= request.getContextPath() %>/complete-appointment"
                                      style="margin:0;">
                                    <input type="hidden" name="appointment_id"
                                           value="<%= View.escape(appt.get("appointment_id")) %>">
                                    <input type="hidden" name="doctor_id"
                                           value="<%= View.escape(selectedDoctorId) %>">
                                    <input type="hidden" name="date"
                                           value="<%= View.escape(selectedDate) %>">
                                    <button type="submit" class="primary">
                                        Mark completed
                                    </button>
                                </form>
                            <% } else { %>
                                &mdash;
                            <% } %>
                        </td>

                    </tr>

                <% } %>

            </tbody>

        </table>

    <% } %>

</div>

</body>
</html>
