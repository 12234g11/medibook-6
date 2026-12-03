<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MediBook - Doctors</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 28px; color: #1f2937; }
        .container { max-width: 980px; margin: auto; }
        .topbar { display: flex; justify-content: space-between; align-items: center; background: #fff; padding: 16px 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; }
        .topbar h2 { margin: 0; }
        .session-info { font-size: 14px; color: #4b5563; }
        .filter-box { background: #fff; padding: 16px 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
        select, button, a.btn { padding: 9px 14px; border-radius: 6px; font-size: 14px; border: 1px solid #d1d5db; text-decoration: none; cursor: pointer; }
        button.primary, a.btn.primary { background: #2563eb; color: #fff; border-color: #2563eb; }
        button.primary:hover, a.btn.primary:hover { background: #1d4ed8; }
        a.btn.secondary { background: #f9fafb; color: #374151; }
        .error { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; padding: 12px 16px; border-radius: 8px; margin-bottom: 18px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
        .doc-card { background: #fff; padding: 18px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); display: flex; flex-direction: column; justify-content: space-between; }
        .doc-name { font-size: 18px; font-weight: bold; margin: 0 0 8px 0; }
        .meta { font-size: 14px; color: #4b5563; margin-bottom: 6px; }
        .fee { font-size: 16px; font-weight: bold; color: #047857; margin: 10px 0 14px 0; }
        .empty { background: #fff; padding: 24px; border-radius: 10px; text-align: center; color: #6b7280; }
    </style>
</head>
<body>
<div class="container">
    <div class="topbar">
        <h2>Available Doctors</h2>
        <div class="session-info">
            Patient ID: <strong><%= session.getAttribute("patient_id") %></strong>
        </div>
    </div>

    <%
        String errorMessage = (String) request.getAttribute("errorMessage");
        if (errorMessage != null && !errorMessage.isEmpty()) {
    %>
        <div class="error"><%= errorMessage %></div>
    <%
        }

        String selectedSpecialty = (String) request.getAttribute("selectedSpecialty");
        if (selectedSpecialty == null) selectedSpecialty = "";
        List<String> specialties = (List<String>) request.getAttribute("specialties");
    %>

    <form class="filter-box" method="get" action="index">
        <label for="specialty"><strong>Specialty:</strong></label>
        <select id="specialty" name="specialty">
            <option value="">All Specialties</option>
            <%
                if (specialties != null) {
                    for (String spec : specialties) {
                        boolean isSelected = spec.equalsIgnoreCase(selectedSpecialty);
            %>
                <option value="<%= spec %>" <%= isSelected ? "selected" : "" %>><%= spec %></option>
            <%
                    }
                }
            %>
        </select>
        <button type="submit" class="primary">Filter</button>
        <% if (!selectedSpecialty.isEmpty()) { %>
            <a href="index" class="btn secondary">Reset</a>
        <% } %>
    </form>

    <%
        List doctors = (List) request.getAttribute("doctors");
        if (doctors == null || doctors.isEmpty()) {
    %>
        <div class="empty">No doctors found for the selected filter.</div>
    <%
        } else {
    %>
        <div class="grid">
            <%
                for (Object docObj : doctors) {
                    Map doc = (Map) docObj;
                    String docId = doc.get("id") != null ? doc.get("id").toString() : "";
                    String docName = doc.get("name") != null ? doc.get("name").toString() : "";
                    String docSpec = doc.get("specialty") != null ? doc.get("specialty").toString() : "";
                    String docClinic = doc.get("clinic") != null ? doc.get("clinic").toString() : "";
                    String docFee = doc.get("formattedFee") != null ? doc.get("formattedFee").toString() : "";
            %>
                <div class="doc-card">
                    <div>
                        <div class="doc-name"><%= docName %></div>
                        <div class="meta"><strong>Specialty:</strong> <%= docSpec %></div>
                        <% if (!docClinic.isEmpty()) { %>
                            <div class="meta"><strong>Clinic:</strong> <%= docClinic %></div>
                        <% } %>
                        <div class="fee"><%= docFee %></div>
                    </div>
                    <a class="btn primary" href="slots?doctor_id=<%= docId %>">View Available Slots</a>
                </div>
            <%
                }
            %>
        </div>
    <%
        }
    %>
</div>
</body>
</html>