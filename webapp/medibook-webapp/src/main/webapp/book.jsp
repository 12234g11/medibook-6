
<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.google.gson.JsonObject"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>

<%
    JsonObject doctor = (JsonObject) request.getAttribute("doctor");
    JsonObject slot = (JsonObject) request.getAttribute("slot");
    JsonObject quote = (JsonObject) request.getAttribute("quote");

    if (doctor == null || slot == null || quote == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }

    String insurancePlan = View.text(quote, "insurance_plan");

    if (insurancePlan.isEmpty()) {
        insurancePlan = "No insurance";
    }
%>

<!DOCTYPE html>
<html lang="en">

<head>

    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title><%= ConfigUtil.getClinicName() %> - Booking Summary</title>

    <style>

        body {
            font-family: Arial, sans-serif;
            background: #f4f7fa;
            margin: 0;
            padding: 30px;
            color: #1f2937;
        }

        .container {
            max-width: 850px;
            margin: auto;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        }

        h2, h3 {
            margin-top: 0;
        }

        .details {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 18px;
        }

        .label {
            color: #6b7280;
            font-size: 13px;
            margin-bottom: 5px;
        }

        .value {
            font-weight: bold;
            font-size: 16px;
        }

        .price-row {
            display: flex;
            justify-content: space-between;
            padding: 13px 0;
            border-bottom: 1px solid #e5e7eb;
        }

        .total {
            font-size: 21px;
            font-weight: bold;
            color: #047857;
            border-bottom: none;
            margin-top: 10px;
        }

        textarea {
            width: 100%;
            min-height: 100px;
            padding: 12px;
            border: 1px solid #d1d5db;
            border-radius: 7px;
            box-sizing: border-box;
            resize: vertical;
            font-family: Arial, sans-serif;
        }

        button, .back {
            padding: 12px 20px;
            border-radius: 7px;
            border: none;
            cursor: pointer;
            font-size: 15px;
            text-decoration: none;
        }

        button {
            background: #2563eb;
            color: white;
        }

        button:hover {
            background: #1d4ed8;
        }

        .back {
            background: #e5e7eb;
            color: #374151;
            display: inline-block;
        }

        .actions {
            display: flex;
            gap: 12px;
            margin-top: 20px;
        }

        @media(max-width: 600px) {
            .details {
                grid-template-columns: 1fr;
            }
        }

    </style>

</head>

<body>

<div class="container">

    <div class="card">

        <h2>Booking Summary</h2>

        <div class="details">

            <div>
                <div class="label">Doctor</div>
                <div class="value">
                    <%= View.escape(View.text(doctor, "name")) %>
                </div>
            </div>

            <div>
                <div class="label">Specialty</div>
                <div class="value">
                    <%= View.escape(View.text(doctor, "specialty")) %>
                </div>
            </div>

            <div>
                <div class="label">Room</div>
                <div class="value">
                    <%= View.escape(View.text(doctor, "room")) %>
                </div>
            </div>

            <div>
                <div class="label">Appointment Date</div>
                <div class="value">
                    <%= View.escape(View.text(slot, "slot_date")) %>
                </div>
            </div>

            <div>
                <div class="label">Appointment Time</div>
                <div class="value">
                    <%= View.escape(View.text(slot, "start_time")) %>
                </div>
            </div>

            <div>
                <div class="label">Insurance Plan</div>
                <div class="value">
                    <%= View.escape(insurancePlan) %>
                </div>
            </div>

        </div>

    </div>


    <div class="card">

        <h3>Price Breakdown</h3>

        <div class="price-row">
            <span>Consultation Fee</span>
            <strong><%= View.money(quote, "consultation_fee") %></strong>
        </div>

        <div class="price-row">
            <span>Loyalty Discount</span>
            <strong>- <%= View.money(quote, "loyalty_discount") %></strong>
        </div>

        <div class="price-row">
            <span>Insurance Coverage</span>
            <strong>- <%= View.money(quote, "insurance_covered") %></strong>
        </div>

        <div class="price-row">
            <span>Booking Fee</span>
            <strong><%= View.money(quote, "booking_fee") %></strong>
        </div>

        <div class="price-row total">
            <span>Total Amount</span>
            <span><%= View.money(quote, "total") %></span>
        </div>

    </div>


    <div class="card">

        <h3>Reason for Visit</h3>

        <form method="post"
              action="<%= request.getContextPath() %>/confirm-booking">

            <input type="hidden"
                   name="doctor_id"
                   value="<%= View.escape(request.getAttribute("doctorId")) %>">

            <input type="hidden"
                   name="slot_id"
                   value="<%= View.escape(request.getAttribute("slotId")) %>">

            <label for="reason">
                Please describe the reason for your appointment:
            </label>

            <br><br>

            <textarea
                id="reason"
                name="reason"
                maxlength="255"
                required
                placeholder="Enter your reason for visiting the doctor..."></textarea>

            <div class="actions">

                <a class="back"
                   href="<%= request.getContextPath() %>/slots?doctor_id=<%= View.escape(request.getAttribute("doctorId")) %>">
                    Back
                </a>

                <button type="submit">
                    Confirm Appointment
                </button>

            </div>

        </form>

    </div>

</div>

</body>
</html>
