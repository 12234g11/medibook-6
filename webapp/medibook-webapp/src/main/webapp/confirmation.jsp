<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.google.gson.JsonObject"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%
    JsonObject booking = (JsonObject) request.getAttribute("booking");
    if (booking == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }
    JsonObject doctor = booking.has("doctor") && booking.get("doctor").isJsonObject()
            ? booking.getAsJsonObject("doctor") : new JsonObject();
    JsonObject slot = booking.has("slot") && booking.get("slot").isJsonObject()
            ? booking.getAsJsonObject("slot") : new JsonObject();
    JsonObject invoice = booking.has("invoice") && booking.get("invoice").isJsonObject()
            ? booking.getAsJsonObject("invoice") : new JsonObject();
    boolean sent = "SENT".equals(View.text(booking, "notification"));
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><%= View.escape(ConfigUtil.getClinicName()) %> - Appointment Confirmation</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 24px; background: #f4f7fa; color: #1f2937; }
        main { max-width: 640px; margin: auto; padding: 24px; border-radius: 12px; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
        dl { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
        dt { color: #4b5563; } dd { margin: 0; overflow-wrap: anywhere; }
        .success { color: #047857; font-weight: bold; }
        .notice { background: #fef3c7; padding: 14px; border-radius: 8px; }
        .actions { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 20px; }
        a.btn { display: inline-block; padding: 9px 14px; border-radius: 6px; text-decoration: none; border: 1px solid #d1d5db; color: #374151; background: #fff; font-size: 14px; }
        a.btn.primary { background: #2563eb; color: #fff; border-color: #2563eb; }
    </style>
</head>
<body><main>
    <h1>Appointment Confirmation</h1>
    <p class="success">Your appointment is confirmed!</p>
    <dl>
        <dt>Appointment Number</dt><dd>#<%= View.escape(View.text(booking, "appointment_id")) %></dd>
        <dt>Status</dt><dd><%= View.escape(View.text(booking, "status")) %></dd>
        <dt>Doctor</dt><dd><%= View.escape(View.text(doctor, "name")) %></dd>
        <dt>Room</dt><dd><%= View.escape(View.text(doctor, "room")) %></dd>
        <dt>Date</dt><dd><%= View.escape(View.text(slot, "slot_date")) %></dd>
        <dt>Time</dt><dd><%= View.escape(View.text(slot, "start_time")) %></dd>
        <dt>Insurance Covered</dt><dd><%= View.escape(View.money(invoice, "insurance_covered")) %></dd>
        <dt>Booking Fee</dt><dd><%= View.escape(View.money(invoice, "booking_fee")) %></dd>
        <dt>Total to Pay</dt><dd><%= View.escape(View.money(invoice, "total")) %></dd>
        <dt>Notification</dt><dd><%= sent ? "SENT" : "FAILED" %></dd>
    </dl>
    <% if (!sent) { %>
    <p class="notice">Your booking is confirmed, but the confirmation notification could not be sent.</p>
    <% } %>
    <div class="actions">
        <a href="<%= request.getContextPath() %>/my-appointments" class="btn primary">My Appointments</a>
        <a href="<%= request.getContextPath() %>/index" class="btn">Browse Doctors</a>
        <a href="<%= request.getContextPath() %>/doctor-dashboard" class="btn">Doctor Dashboard</a>
    </div>
</main></body>
</html>
