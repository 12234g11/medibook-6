<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>
<%@page import="java.util.Set"%>

<%
    if (request.getAttribute("doctors") == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }

    String selectedSpecialty =
            (String) request.getAttribute("selectedSpecialty");

    if (selectedSpecialty == null) {
        selectedSpecialty = "";
    }

    Set<String> specialties =
            (Set<String>) request.getAttribute("specialties");

    List<Map<String, String>> doctors =
            (List<Map<String, String>>) request.getAttribute("doctors");
%>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title><%= ConfigUtil.getClinicName() %> - Doctors</title>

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
            gap: 12px;
            flex-wrap: wrap;
        }

        .topbar h2 {
            margin: 0;
        }

        .session-info {
            font-size: 14px;
            color: #4b5563;
            display: flex;
            gap: 10px;
            align-items: center;
            flex-wrap: wrap;
        }

        .session-info form {
            margin: 0;
        }

        .filter-box {
            background: #fff;
            padding: 16px 22px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 20px;
            display: flex;
            gap: 12px;
            align-items: center;
            flex-wrap: wrap;
        }

        select, button, a.btn {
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

        a.btn.secondary {
            background: #f9fafb;
            color: #374151;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 16px;
        }

        .doc-card {
            background: #fff;
            padding: 18px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }

        .doc-name {
            font-size: 18px;
            font-weight: bold;
            margin: 0 0 8px 0;
        }

        .meta {
            font-size: 14px;
            color: #4b5563;
            margin-bottom: 6px;
        }

        .fee {
            font-size: 16px;
            font-weight: bold;
            color: #047857;
            margin: 10px 0 14px 0;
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

        <h2>
            <%= ConfigUtil.getClinicName() %> - Our Doctors
        </h2>

        <div class="session-info">

            <a href="<%= request.getContextPath() %>/my-appointments"
               class="btn secondary">
                My Appointments
            </a>

            <a href="<%= request.getContextPath() %>/doctor-dashboard"
               class="btn secondary">
                Doctor Dashboard
            </a>

            <span>
                Signed in as
                <strong>
                    <%= View.escape(session.getAttribute("patient_name")) %>
                </strong>
            </span>

            <form method="post"
                  action="<%= request.getContextPath() %>/logout">

                <button type="submit">Logout</button>

            </form>

        </div>

    </div>

    <form class="filter-box"
          method="get"
          action="<%= request.getContextPath() %>/index">

        <label for="specialty">
            <strong>Specialty:</strong>
        </label>

        <select id="specialty" name="specialty">

            <option value="">All Specialties</option>

            <%
                if (specialties != null) {

                    for (String spec : specialties) {

                        if (spec == null) {
                            continue;
                        }

                        boolean isSelected =
                                spec.equalsIgnoreCase(selectedSpecialty);
            %>

                <option value="<%= View.escape(spec) %>"
                        <%= isSelected ? "selected" : "" %>>

                    <%= View.escape(spec) %>

                </option>

            <%
                    }
                }
            %>

        </select>

        <button type="submit" class="primary">
            Filter
        </button>

        <% if (!selectedSpecialty.isEmpty()) { %>

            <a href="<%= request.getContextPath() %>/index"
               class="btn secondary">
                Reset
            </a>

        <% } %>

    </form>

    <% if (doctors == null || doctors.isEmpty()) { %>

        <div class="empty">
            No doctors found for the selected filter.
        </div>

    <% } else { %>

        <div class="grid">

            <%
                for (Map<String, String> doctor : doctors) {

                    if (doctor == null) {
                        continue;
                    }
            %>

                <div class="doc-card">

                    <div>

                        <div class="doc-name">
                            <%= View.escape(doctor.get("name")) %>
                        </div>

                        <div class="meta">
                            <strong>Specialty:</strong>
                            <%= View.escape(doctor.get("specialty")) %>
                        </div>

                        <div class="meta">
                            <strong>Room:</strong>
                            <%= View.escape(doctor.get("room")) %>
                        </div>

                        <div class="fee">
                            <%= View.escape(doctor.get("fee")) %>
                        </div>

                    </div>

                    <a class="btn primary"
                       href="<%= request.getContextPath() %>/slots?doctor_id=<%= View.escape(doctor.get("id")) %>">

                        View Available Slots

                    </a>

                </div>

            <% } %>

        </div>

    <% } %>

</div>

</body>
</html>