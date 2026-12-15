<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>
<%@page import="java.util.Locale"%>

<%
    if (request.getAttribute("appointments") == null) {
        response.sendRedirect(request.getContextPath() + "/my-appointments");
        return;
    }

    List<Map<String, String>> appointments =
            (List<Map<String, String>>) request.getAttribute("appointments");

    String completedVisits =
            (String) request.getAttribute("completedVisits");

    String insurancePlan =
            (String) request.getAttribute("insurancePlan");

    if (insurancePlan == null || insurancePlan.isEmpty()) {
        insurancePlan = "No insurance";
    }

    boolean cancelledBanner =
            "1".equals(request.getParameter("cancelled"));

    boolean rescheduledBanner =
            "1".equals(request.getParameter("rescheduled"));
%>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title><%= ConfigUtil.getClinicName() %> - My Appointments</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f7fa;
            margin: 0;
            padding: 28px;
            color: #1f2937;
        }

        .container {
            max-width: 980px;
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
            align-items: center;
            flex-wrap: wrap;
        }

        .nav-links form {
            margin: 0;
        }

        button, a.btn {
            padding: 9px 14px;
            border-radius: 6px;
            font-size: 14px;
            border: 1px solid #d1d5db;
            text-decoration: none;
            cursor: pointer;
            background: #fff;
            color: #374151;
        }

        a.btn.primary {
            background: #2563eb;
            color: #fff;
            border-color: #2563eb;
        }

        a.btn.primary:hover {
            background: #1d4ed8;
        }

        button.danger {
            background: #dc2626;
            color: #fff;
            border-color: #dc2626;
        }

        button.danger:hover {
            background: #b91c1c;
        }

        .appt-actions {
            display: flex;
            flex-direction: column;
            gap: 8px;
            align-items: flex-end;
        }

        .appt-actions form {
            margin: 0;
        }

        .reschedule-form {
            display: inline-flex;
            gap: 6px;
            align-items: center;
        }

        .reschedule-input {
            width: 115px;
            padding: 8px 10px;
            border: 1px solid #d1d5db;
            border-radius: 6px;
            font-size: 14px;
        }

        .summary-bar {
            background: #fff;
            padding: 14px 22px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 20px;
            display: flex;
            gap: 24px;
            font-size: 14px;
            color: #4b5563;
            flex-wrap: wrap;
        }

        .alert-success {
            background: #ecfdf5;
            border: 1px solid #a7f3d0;
            color: #065f46;
            padding: 12px 18px;
            border-radius: 8px;
            margin-bottom: 18px;
            font-size: 14px;
        }

        .appt-card {
            background: #fff;
            padding: 18px 22px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 14px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            flex-wrap: wrap;
        }

        .appt-title {
            font-size: 17px;
            font-weight: bold;
            margin-bottom: 6px;
        }

        .meta {
            font-size: 14px;
            color: #4b5563;
            margin-bottom: 4px;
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
            padding: 28px;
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
            <%= ConfigUtil.getClinicName() %> - My Appointments
        </h2>

        <div class="nav-links">

            <a href="<%= request.getContextPath() %>/index"
               class="btn primary">
                Browse Doctors
            </a>

            <a href="<%= request.getContextPath() %>/doctor-dashboard"
               class="btn">
                Doctor Dashboard
            </a>

            <form method="post"
                  action="<%= request.getContextPath() %>/logout">

                <button type="submit">Logout</button>

            </form>

        </div>

    </div>

    <div class="summary-bar">

        <div>
            <strong>Patient:</strong>
            <%= View.escape(session.getAttribute("patient_name")) %>
        </div>

        <div>
            <strong>Insurance Plan:</strong>
            <%= View.escape(insurancePlan) %>
        </div>

        <% if (completedVisits != null
                && !completedVisits.isEmpty()) { %>

            <div>
                <strong>Completed Visits:</strong>
                <%= View.escape(completedVisits) %>
            </div>

        <% } %>

    </div>

    <% if (cancelledBanner) { %>

        <div class="alert-success">
            Appointment cancelled successfully.
            The time slot has been released.
        </div>

    <% } %>

    <% if (rescheduledBanner) { %>

        <div class="alert-success">
            Appointment rescheduled successfully.
        </div>

    <% } %>

    <% if (appointments.isEmpty()) { %>

        <div class="empty">

            You have no appointments yet.

            <a href="<%= request.getContextPath() %>/index">
                Book your first visit
            </a>.

        </div>

    <% } else { %>

        <%
            for (Map<String, String> appt : appointments) {

                if (appt == null) {
                    continue;
                }

                String status = appt.get("status");
                String doctorName = appt.get("doctor_name");
                String slotDate = appt.get("slot_date");
                String startTime = appt.get("start_time");
                String room = appt.get("room");
                String reason = appt.get("reason");

                if (status == null) {
                    status = "";
                }

                String badgeStatus = status.toUpperCase(Locale.ROOT);

                String doctorLabel =
                        doctorName == null || doctorName.isEmpty()
                        ? "Doctor #" + appt.get("doctor_id")
                        : doctorName;

                String dateLabel =
                        slotDate == null || slotDate.isEmpty()
                        ? "Slot #" + appt.get("slot_id")
                        : slotDate
                        + (startTime == null || startTime.isEmpty()
                        ? ""
                        : " at " + startTime);
        %>

            <div class="appt-card">

                <div>

                    <div class="appt-title">

                        Appointment
                        #<%= View.escape(appt.get("appointment_id")) %>
                        —
                        <%= View.escape(doctorLabel) %>

                        <span class="badge badge-<%= View.escape(badgeStatus) %>">
                            <%= View.escape(status) %>
                        </span>

                    </div>

                    <div class="meta">

                        <strong>When:</strong>
                        <%= View.escape(dateLabel) %>

                        <% if (room != null && !room.isEmpty()) { %>

                            | <strong>Room:</strong>
                            <%= View.escape(room) %>

                        <% } %>

                    </div>

                    <% if (reason != null && !reason.isEmpty()) { %>

                        <div class="meta">

                            <strong>Reason:</strong>
                            <%= View.escape(reason) %>

                        </div>

                    <% } %>

                </div>

                <% if ("CONFIRMED".equalsIgnoreCase(status)) { %>

                    <div class="appt-actions">

                        <form method="post"
                              action="<%= request.getContextPath() %>/cancel-appointment"
                              onsubmit="return confirm('Cancel this appointment?');">

                            <input type="hidden"
                                   name="appointment_id"
                                   value="<%= View.escape(appt.get("appointment_id")) %>">

                            <button type="submit" class="danger">
                                Cancel Appointment
                            </button>

                        </form>

                        <form method="post"
                              action="<%= request.getContextPath() %>/reschedule-appointment"
                              class="reschedule-form">

                            <input type="hidden"
                                   name="appointment_id"
                                   value="<%= View.escape(appt.get("appointment_id")) %>">

                            <input type="number"
                                   name="new_slot_id"
                                   min="1"
                                   required
                                   placeholder="New Slot ID"
                                   class="reschedule-input">

                            <button type="submit">
                                Reschedule
                            </button>

                        </form>

                    </div>

                <% } %>

            </div>

        <% } %>

    <% } %>

</div>

</body>
</html>
