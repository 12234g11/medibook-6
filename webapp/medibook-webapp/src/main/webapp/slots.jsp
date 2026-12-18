<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>

<%
    if (request.getAttribute("slotsByDate") == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }

    Map<String, List<Map<String, String>>> slotsByDate =
            (Map<String, List<Map<String, String>>>)
            request.getAttribute("slotsByDate");
%>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title><%= ConfigUtil.getClinicName() %> - Available Slots</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f7fa;
            margin: 0;
            padding: 28px;
            color: #1f2937;
        }

        .container {
            max-width: 920px;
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
            gap: 12px;
            flex-wrap: wrap;
        }

        .topbar h2 {
            margin: 0;
        }

        .meta {
            font-size: 14px;
            color: #4b5563;
            margin-top: 6px;
        }

        .nav-links {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        a.btn {
            display: inline-block;
            padding: 9px 14px;
            border-radius: 6px;
            font-size: 14px;
            text-decoration: none;
            border: 1px solid #d1d5db;
            background: #f9fafb;
            color: #374151;
        }

        .date-group {
            background: #fff;
            padding: 18px 22px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 16px;
        }

        .date-title {
            font-size: 16px;
            font-weight: bold;
            color: #1e40af;
            margin: 0 0 12px 0;
            padding-bottom: 8px;
            border-bottom: 1px solid #e5e7eb;
        }

        .slots-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }

        .slot-badge {
            display: inline-block;
            padding: 10px 16px;
            border-radius: 8px;
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            color: #1d4ed8;
            font-weight: bold;
            font-size: 14px;
            text-decoration: none;
            transition: 0.2s;
        }

        .slot-badge:hover {
            background: #2563eb;
            color: white;
        }

        .empty {
            background: #fff;
            padding: 24px;
            border-radius: 10px;
            text-align: center;
            color: #6b7280;
        }
    </style>
</head>

<body>

<div class="container">

    <div class="topbar">

        <div>

            <h2>
                Available Slots -
                <%= View.escape(request.getAttribute("doctorName")) %>
            </h2>

            <div class="meta">

                <%= View.escape(request.getAttribute("doctorSpecialty")) %>

                | Room
                <%= View.escape(request.getAttribute("doctorRoom")) %>

                | <%= View.escape(request.getAttribute("doctorFee")) %>

            </div>

        </div>

        <div class="nav-links">

            <a href="<%= request.getContextPath() %>/my-appointments"
               class="btn">
                My Appointments
            </a>

            <a href="<%= request.getContextPath() %>/doctor-dashboard"
               class="btn">
                Doctor Dashboard
            </a>

            <a href="<%= request.getContextPath() %>/index"
               class="btn">
                Back to Doctors
            </a>

        </div>

    </div>

    <% if (slotsByDate == null || slotsByDate.isEmpty()) { %>

        <div class="empty">
            No available slots found for this doctor.
        </div>

    <% } else { %>

        <%
            for (Map.Entry<String, List<Map<String, String>>> day
                    : slotsByDate.entrySet()) {
        %>

            <div class="date-group">

                <div class="date-title">
                    <%= View.escape(day.getKey()) %>
                </div>

                <div class="slots-wrap">

                    <%
                        List<Map<String, String>> slots = day.getValue();

                        if (slots != null) {

                            for (Map<String, String> slot : slots) {
                    %>

                        <a class="slot-badge"
                           href="<%= request.getContextPath() %>/quote?doctor_id=<%= View.escape(request.getAttribute("doctorId")) %>&amp;slot_id=<%= View.escape(slot.get("id")) %>">

                            <%= View.escape(slot.get("time")) %>
                            - Select

                        </a>

                    <%
                            }
                        }
                    %>

                </div>

            </div>

        <% } %>

    <% } %>

</div>

</body>
</html>