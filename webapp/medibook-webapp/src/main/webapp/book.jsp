<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.google.gson.JsonObject"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%
    // This page must be opened through QuoteServlet, not directly.
    if (request.getAttribute("doctorId") == null
            || request.getAttribute("slotId") == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }

    Boolean quoteReady = (Boolean) request.getAttribute("quoteReady");
    boolean hasQuote = Boolean.TRUE.equals(quoteReady);
    JsonObject quote = (JsonObject) request.getAttribute("quote");
    String reason = (String) request.getAttribute("reason");
    String errorMessage = (String) request.getAttribute("errorMessage");
    if (reason == null) reason = "";
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><%= ConfigUtil.getClinicName() %> - Book Appointment</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 28px; color: #1f2937; }
        .container { max-width: 760px; margin: auto; }
        .topbar { display: flex; justify-content: space-between; align-items: center; background: #fff; padding: 16px 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; gap: 12px; flex-wrap: wrap; }
        .topbar h2 { margin: 0; }
        .card { background: #fff; padding: 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 18px; }
        .section-title { color: #1e40af; font-size: 17px; margin: 0 0 16px; padding-bottom: 10px; border-bottom: 1px solid #e5e7eb; }
        .details { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
        .detail-label { display: block; color: #6b7280; font-size: 13px; margin-bottom: 5px; }
        .detail-value { font-size: 15px; font-weight: bold; color: #1f2937; }
        label { display: block; font-weight: bold; font-size: 14px; margin-bottom: 8px; }
        textarea { width: 100%; box-sizing: border-box; min-height: 105px; padding: 11px 12px; border: 1px solid #d1d5db; border-radius: 6px; font-family: Arial, sans-serif; font-size: 14px; resize: vertical; }
        textarea:focus { outline: none; border-color: #2563eb; box-shadow: 0 0 0 2px rgba(37,99,235,0.12); }
        .hint { color: #6b7280; font-size: 13px; margin: 7px 0 0; }
        .error { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; padding: 11px 14px; border-radius: 7px; margin-bottom: 16px; font-size: 14px; }
        .price-row { display: flex; justify-content: space-between; gap: 16px; padding: 11px 0; border-bottom: 1px solid #e5e7eb; font-size: 14px; }
        .price-row:last-child { border-bottom: 0; }
        .price-row.total { font-size: 18px; font-weight: bold; color: #047857; padding-top: 16px; }
        .price-value { text-align: right; white-space: nowrap; }
        .actions { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
        .btn { display: inline-block; padding: 10px 16px; border-radius: 6px; font-size: 14px; text-decoration: none; border: 1px solid #d1d5db; background: #f9fafb; color: #374151; cursor: pointer; }
        .btn.primary { background: #2563eb; color: #fff; border-color: #2563eb; }
        .btn.primary:hover { background: #1d4ed8; }
        .note { color: #6b7280; font-size: 13px; line-height: 1.5; margin-top: 12px; }
        @media (max-width: 560px) { body { padding: 16px; } .details { grid-template-columns: 1fr; } }
    </style>
</head>
<body>
<div class="container">
    <div class="topbar">
        <h2><%= ConfigUtil.getClinicName() %> - Book Appointment</h2>
        <span style="font-size:14px;color:#4b5563;">Signed in as <strong><%= View.escape(session.getAttribute("patient_name")) %></strong></span>
    </div>

    <% if (errorMessage != null && !errorMessage.trim().isEmpty()) { %>
        <div class="error"><%= View.escape(errorMessage) %></div>
    <% } %>

    <div class="card">
        <h3 class="section-title">Selected Doctor & Appointment</h3>
        <div class="details">
            <div><span class="detail-label">Doctor</span><span class="detail-value"><%= View.escape(request.getAttribute("doctorName")) %></span></div>
            <div><span class="detail-label">Specialty</span><span class="detail-value"><%= View.escape(request.getAttribute("doctorSpecialty")) %></span></div>
            <div><span class="detail-label">Room</span><span class="detail-value"><%= View.escape(request.getAttribute("doctorRoom")) %></span></div>
            <div><span class="detail-label">Consultation Fee</span><span class="detail-value"><%= View.escape(request.getAttribute("doctorFee")) %></span></div>
            <div><span class="detail-label">Appointment Date</span><span class="detail-value"><%= View.escape(request.getAttribute("slotDate")) %></span></div>
            <div><span class="detail-label">Appointment Time</span><span class="detail-value"><%= View.escape(request.getAttribute("slotTime")) %></span></div>
        </div>
    </div>

    <% if (!hasQuote) { %>
        <div class="card">
            <h3 class="section-title">Reason for Visit</h3>
            <form method="post" action="<%= request.getContextPath() %>/quote">
                <input type="hidden" name="doctor_id" value="<%= View.escape(request.getAttribute("doctorId")) %>">
                <input type="hidden" name="slot_id" value="<%= View.escape(request.getAttribute("slotId")) %>">
                <label for="reason">Please describe the reason for your appointment</label>
                <textarea id="reason" name="reason" maxlength="255" required placeholder="Enter the reason for your visit"><%= View.escape(reason) %></textarea>
                <p class="hint">Maximum 255 characters.</p>
                <div class="actions" style="margin-top:18px;">
                    <a class="btn" href="<%= request.getContextPath() %>/slots?doctor_id=<%= View.escape(request.getAttribute("doctorId")) %>">Back to Slots</a>
                    <button type="submit" class="btn primary">Request Price Quote</button>
                </div>
            </form>
        </div>
    <% } else { %>
        <div class="card">
            <h3 class="section-title">Appointment Price Breakdown</h3>
            <div class="price-row"><span>Consultation Fee</span><span class="price-value"><%= View.escape(View.money(quote, "consultation_fee")) %></span></div>
            <div class="price-row"><span>Loyalty Discount</span><span class="price-value">- <%= View.escape(View.money(quote, "loyalty_discount")) %></span></div>
            <div class="price-row"><span>Insurance Plan</span><span class="price-value"><%= View.escape(View.text(quote, "insurance_plan").isEmpty() ? "None" : View.text(quote, "insurance_plan")) %></span></div>
            <div class="price-row"><span>Insurance Coverage</span><span class="price-value">- <%= View.escape(View.money(quote, "insurance_covered")) %></span></div>
            <div class="price-row"><span>Booking Fee</span><span class="price-value"><%= View.escape(View.money(quote, "booking_fee")) %></span></div>
            <div class="price-row total"><span>Total to Pay</span><span class="price-value"><%= View.escape(View.money(quote, "total")) %></span></div>
            <p class="note">The booking fee is not covered by insurance. The final invoice is calculated and saved by the Billing Service when the appointment is confirmed.</p>
        </div>

        <div class="card">
            <h3 class="section-title">Confirm Your Booking</h3>
            <p style="font-size:14px;line-height:1.6;margin-top:0;"><strong>Reason:</strong> <%= View.escape(reason) %></p>
            <form method="post" action="<%= request.getContextPath() %>/book">
                <input type="hidden" name="doctor_id" value="<%= View.escape(request.getAttribute("doctorId")) %>">
                <input type="hidden" name="slot_id" value="<%= View.escape(request.getAttribute("slotId")) %>">
                <input type="hidden" name="reason" value="<%= View.escape(reason) %>">
                <div class="actions">
                    <a class="btn" href="<%= request.getContextPath() %>/quote?doctor_id=<%= View.escape(request.getAttribute("doctorId")) %>&amp;slot_id=<%= View.escape(request.getAttribute("slotId")) %>">Change Details</a>
                    <button type="submit" class="btn primary">Confirm Appointment</button>
                </div>
            </form>
            <p class="note">Your appointment is not booked yet. It will be confirmed after the booking request is successfully processed.</p>
        </div>
    <% } %>
</div>
</body>
</html>
