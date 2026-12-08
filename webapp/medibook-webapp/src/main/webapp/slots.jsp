<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MediBook - Available Slots</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 28px; color: #1f2937; }
        .container { max-width: 920px; margin: auto; }
        .topbar { display: flex; justify-content: space-between; align-items: center; background: #fff; padding: 16px 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; gap: 12px; flex-wrap: wrap; }
        .topbar h2 { margin: 0; }
        a.btn { display: inline-block; padding: 9px 14px; border-radius: 6px; font-size: 14px; text-decoration: none; border: 1px solid #d1d5db; background: #f9fafb; color: #374151; }
        .error { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; padding: 12px 16px; border-radius: 8px; margin-bottom: 18px; }
        .date-group { background: #fff; padding: 18px 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 16px; }
        .date-title { font-size: 16px; font-weight: bold; color: #1e40af; margin: 0 0 12px 0; padding-bottom: 8px; border-bottom: 1px solid #e5e7eb; }
        .slots-wrap { display: flex; flex-wrap: wrap; gap: 10px; }
        .slot-form { margin: 0; }
        .slot-btn { padding: 9px 14px; border-radius: 8px; background: #eff6ff; border: 1px solid #bfdbfe; color: #1d4ed8; font-weight: bold; font-size: 14px; cursor: pointer; transition: background 0.15s; }
        .slot-btn:hover { background: #2563eb; color: #ffffff; border-color: #2563eb; }
        .empty { background: #fff; padding: 24px; border-radius: 10px; text-align: center; color: #6b7280; }
    </style>
</head>
<body>
<div class="container">
    <%
        String ctx = request.getContextPath();
        String doctorId = (String) request.getAttribute("doctorId");
        String doctorName = (String) request.getAttribute("doctorName");
        String room = request.getAttribute("room") != null ? request.getAttribute("room").toString() : "";
        String heading = (doctorName != null && !doctorName.isEmpty())
                ? "Available Slots - " + doctorName
                : "Available Slots (Doctor #" + (doctorId != null ? doctorId : "") + ")";
    %>

    <div class="topbar">
        <h2><%= heading %></h2>
        <a href="<%= ctx %>/index" class="btn">Back to Doctors</a>
    </div>

    <%
        String errorMessage = (String) request.getAttribute("errorMessage");
        if (errorMessage != null && !errorMessage.isEmpty()) {
    %>
        <div class="error"><%= errorMessage %></div>
    <%
        }

        Map slotsByDate = (Map) request.getAttribute("slotsByDate");

        if (slotsByDate == null || slotsByDate.isEmpty()) {
    %>
        <div class="empty">No available slots found for this doctor.</div>
    <%
        } else {
            for (Object keyObj : slotsByDate.keySet()) {
                String slotDate = keyObj != null ? keyObj.toString() : "";
                List daySlots = (List) slotsByDate.get(keyObj);
    %>
        <div class="date-group">
            <div class="date-title"><%= slotDate %></div>
            <div class="slots-wrap">
                <%
                    if (daySlots != null) {
                        for (Object slotObj : daySlots) {
                            Map slot = (Map) slotObj;
                            Object timeLabelObj = slot != null ? slot.get("timeLabel") : "";
                            String timeLabel = timeLabelObj != null ? timeLabelObj.toString() : "";

                            Object slotIdObj = null;
                            if (slot != null) {
                                slotIdObj = slot.get("slot_id") != null ? slot.get("slot_id") : slot.get("id");
                                if (slotIdObj == null) {
                                    slotIdObj = slot.get("slotId");
                                }
                            }
                            String slotId = slotIdObj != null ? slotIdObj.toString() : "";

                            Object startTimeObj = (slot != null && slot.get("start_time") != null) ? slot.get("start_time") : timeLabel;
                            String startTime = startTimeObj != null ? startTimeObj.toString() : "";

                            Object slotRoomObj = (slot != null && slot.get("room") != null) ? slot.get("room") : room;
                            String slotRoom = slotRoomObj != null ? slotRoomObj.toString() : "";
                %>
                    <form action="<%= ctx %>/book" method="get" class="slot-form">
                        <input type="hidden" name="doctor_id" value="<%= doctorId != null ? doctorId : "" %>">
                        <input type="hidden" name="doctor_name" value="<%= doctorName != null ? doctorName : "" %>">
                        <input type="hidden" name="room" value="<%= slotRoom %>">
                        <input type="hidden" name="slot_id" value="<%= slotId %>">
                        <input type="hidden" name="slot_date" value="<%= slotDate %>">
                        <input type="hidden" name="start_time" value="<%= startTime %>">
                        <button type="submit" class="slot-btn"><%= timeLabel %> — Book</button>
                    </form>
                <%
                        }
                    }
                %>
            </div>
        </div>
    <%
            }
        }
    %>
</div>
</body>
</html>