<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%
    String ctx = request.getContextPath();
    String errorMessage = (String) request.getAttribute("errorMessage");
    Boolean bookingSuccess = (Boolean) request.getAttribute("bookingSuccess");
    if (bookingSuccess == null) {
        bookingSuccess = Boolean.FALSE;
    }

    String appointmentId = (String) request.getAttribute("appointmentId");
    String status = (String) request.getAttribute("status");
    String doctorName = (String) request.getAttribute("doctorName");
    String room = (String) request.getAttribute("room");
    String slotDate = (String) request.getAttribute("slotDate");
    String startTime = (String) request.getAttribute("startTime");
    String totalToPay = (String) request.getAttribute("totalToPay");
    String insuranceCovered = (String) request.getAttribute("insuranceCovered");
    String bookingFee = (String) request.getAttribute("bookingFee");
    String notificationStatus = (String) request.getAttribute("notificationStatus");
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Appointment Confirmation - MediBook</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 24px; background: #f5f7fa; color: #1f2937; }
        .card { max-width: 640px; margin: 0 auto; background: #ffffff; border-radius: 10px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        h2 { margin-top: 0; }
        .alert-success { background: #ecfdf5; border: 1px solid #a7f3d0; color: #065f46; padding: 12px 14px; border-radius: 8px; margin-bottom: 16px; font-weight: bold; }
        .alert-error { background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; padding: 12px 14px; border-radius: 8px; margin-bottom: 16px; }
        .details-box { background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 14px 16px; margin-bottom: 18px; }
        .row { display: flex; justify-content: space-between; padding: 7px 0; border-bottom: 1px dashed #e5e7eb; }
        .row:last-child { border-bottom: none; }
        .total-row { font-weight: bold; font-size: 1.08em; padding-top: 10px; }
        .badge-sent { background: #dbeafe; color: #1e40af; padding: 2px 8px; border-radius: 12px; font-size: 0.9em; font-weight: bold; }
        .badge-failed { background: #fef3c7; color: #92400e; padding: 2px 8px; border-radius: 12px; font-size: 0.9em; font-weight: bold; }
        .actions { display: flex; gap: 12px; flex-wrap: wrap; }
        .btn-primary { background: #2563eb; color: #fff; text-decoration: none; padding: 10px 16px; border-radius: 6px; font-weight: bold; }
        .btn-secondary { background: #e5e7eb; color: #111827; text-decoration: none; padding: 10px 16px; border-radius: 6px; }
    </style>
</head>
<body>
<div class="card">
    <h2>Appointment Confirmation</h2>

    <% if (errorMessage != null && !errorMessage.isBlank()) { %>
        <div class="alert-error"><%= errorMessage %></div>
    <% } %>

    <% if (bookingSuccess) { %>
        <div class="alert-success">Your appointment is confirmed!</div>

        <div class="details-box">
            <div class="row"><span>Appointment Number:</span><strong>#<%= appointmentId %></strong></div>
            <div class="row"><span>Status:</span><strong><%= status %></strong></div>
            <div class="row"><span>Doctor:</span><strong><%= doctorName %></strong></div>
            <% if (room != null && !room.isBlank()) { %>
                <div class="row"><span>Room:</span><span><%= room %></span></div>
            <% } %>
            <div class="row"><span>Date:</span><span><%= slotDate %></span></div>
            <div class="row"><span>Time:</span><span><%= startTime %></span></div>
            <div class="row"><span>Insurance Covered:</span><span><%= insuranceCovered %></span></div>
            <div class="row"><span>Booking Fee:</span><span><%= bookingFee %></span></div>
            <div class="row total-row"><span>Total to Pay:</span><span><%= totalToPay %></span></div>
            <div class="row">
                <span>Notification Status:</span>
                <span>
                    <% if ("SENT".equalsIgnoreCase(notificationStatus)) { %>
                        <span class="badge-sent">SENT</span>
                    <% } else { %>
                        <span class="badge-failed"><%= notificationStatus %></span>
                    <% } %>
                </span>
            </div>
        </div>
    <% } %>

    <div class="actions">
        <a href="<%= ctx %>/index" class="btn-primary">Browse Doctors</a>
    </div>
</div>
</body>
</html>