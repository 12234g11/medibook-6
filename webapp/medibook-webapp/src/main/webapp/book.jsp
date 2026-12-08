<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%
    String ctx = request.getContextPath();
    String errorMessage = (String) request.getAttribute("errorMessage");
    Boolean quoteReady = (Boolean) request.getAttribute("quoteReady");
    if (quoteReady == null) {
        quoteReady = Boolean.FALSE;
    }
    String patientId = (String) request.getAttribute("patientId");
    String doctorId = (String) request.getAttribute("doctorId");
    String slotId = (String) request.getAttribute("slotId");
    String doctorName = (String) request.getAttribute("doctorName");
    String room = (String) request.getAttribute("room");
    String slotDate = (String) request.getAttribute("slotDate");
    String startTime = (String) request.getAttribute("startTime");
    String reason = (String) request.getAttribute("reason");

    String consultationFee = (String) request.getAttribute("consultationFee");
    String loyaltyDiscount = (String) request.getAttribute("loyaltyDiscount");
    String insurancePlan = (String) request.getAttribute("insurancePlan");
    String insuranceCovered = (String) request.getAttribute("insuranceCovered");
    String bookingFee = (String) request.getAttribute("bookingFee");
    String totalAmount = (String) request.getAttribute("totalAmount");
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Booking Summary & Price Quote - MediBook</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 24px; background: #f5f7fa; color: #1f2937; }
        .card { max-width: 640px; margin: 0 auto; background: #ffffff; border-radius: 10px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        h2 { margin-top: 0; }
        .alert-error { background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; padding: 12px 14px; border-radius: 8px; margin-bottom: 16px; }
        .summary-box, .price-box { background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 14px 16px; margin-bottom: 18px; }
        .row { display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px dashed #e5e7eb; }
        .row:last-child { border-bottom: none; }
        .total-row { font-weight: bold; font-size: 1.08em; padding-top: 10px; }
        label { display: block; font-weight: bold; margin-bottom: 6px; }
        input[type="text"] { width: 100%; box-sizing: border-box; padding: 10px; border: 1px solid #cbd5e1; border-radius: 6px; margin-bottom: 14px; }
        .actions { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
        .btn-primary { background: #2563eb; color: #fff; border: none; padding: 11px 18px; border-radius: 6px; cursor: pointer; font-weight: bold; }
        .btn-primary:hover { background: #1d4ed8; }
        .btn-secondary { background: #e5e7eb; color: #111827; text-decoration: none; padding: 10px 16px; border-radius: 6px; }
    </style>
</head>
<body>
<div class="card">
    <h2>Booking Summary &amp; Price Breakdown</h2>

    <% if (errorMessage != null && !errorMessage.isBlank()) { %>
        <div class="alert-error"><%= errorMessage %></div>
    <% } %>

    <div class="summary-box">
        <div class="row"><span>Doctor:</span><strong><%= doctorName != null && !doctorName.isBlank() ? doctorName : ("Doctor #" + doctorId) %></strong></div>
        <% if (room != null && !room.isBlank()) { %>
            <div class="row"><span>Room:</span><span><%= room %></span></div>
        <% } %>
        <% if (slotDate != null && !slotDate.isBlank()) { %>
            <div class="row"><span>Date:</span><span><%= slotDate %></span></div>
        <% } %>
        <% if (startTime != null && !startTime.isBlank()) { %>
            <div class="row"><span>Time:</span><span><%= startTime %></span></div>
        <% } %>
    </div>

    <% if (quoteReady) { %>
        <div class="price-box">
            <div class="row"><span>Consultation Fee:</span><span><%= consultationFee %></span></div>
            <div class="row"><span>Loyalty Discount:</span><span>- <%= loyaltyDiscount %></span></div>
            <div class="row"><span>Insurance Plan:</span><span><%= insurancePlan %></span></div>
            <div class="row"><span>Insurance Covered:</span><span>- <%= insuranceCovered %></span></div>
            <div class="row"><span>Booking Fee:</span><span><%= bookingFee %></span></div>
            <div class="row total-row"><span>Total to Pay:</span><span><%= totalAmount %></span></div>
        </div>
    <% } %>

    <form action="<%= ctx %>/confirm-booking" method="post">
        <input type="hidden" name="patient_id" value="<%= patientId != null ? patientId : "" %>">
        <input type="hidden" name="doctor_id" value="<%= doctorId != null ? doctorId : "" %>">
        <input type="hidden" name="slot_id" value="<%= slotId != null ? slotId : "" %>">
        <input type="hidden" name="doctor_name" value="<%= doctorName != null ? doctorName : "" %>">
        <input type="hidden" name="room" value="<%= room != null ? room : "" %>">
        <input type="hidden" name="slot_date" value="<%= slotDate != null ? slotDate : "" %>">
        <input type="hidden" name="start_time" value="<%= startTime != null ? startTime : "" %>">

        <label for="reason">Reason for Visit</label>
        <input type="text" id="reason" name="reason"
               value="<%= reason != null ? reason : "" %>"
               placeholder="e.g., Annual checkup or follow-up" required>

        <div class="actions">
            <button type="submit" class="btn-primary">Confirm Booking</button>
            <a href="<%= ctx %>/index" class="btn-secondary">Back to Doctors</a>
        </div>
    </form>
</div>
</body>
</html>