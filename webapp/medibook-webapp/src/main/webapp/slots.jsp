<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%@page import="java.util.List"%>
<%@page import="java.util.Map"%>
<%
    // Opened directly: there is no doctor yet, so go back to the list.
    if (request.getAttribute("slotsByDate") == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><%= ConfigUtil.getClinicName() %> - Available Slots</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 28px; color: #1f2937; }
        .container { max-width: 920px; margin: auto; }
        .topbar { display: flex; justify-content: space-between; align-items: center; background: #fff; padding: 16px 22px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; gap: 12px; flex-wrap: wrap; }
        .topbar h2 { margin: 0; }
        .meta { font-size: 14px; color: #4b5563; margin-top: 6px; }
        a.btn { display: inline-block; padding: 9px 14px; border-radius: 6px; font-size: 14px; text-decoration: none; border: 1px solid #d1d5db; background: #f9fafb; color: #374151; }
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
        Object doctorIdObj = request.getAttribute("doctorId");
        String doctorId = doctorIdObj != null ? doctorIdObj.toString() : "";
        Object doctorNameObj = request.getAttribute("doctorName");
        String doctorName = doctorNameObj != null ? doctorNameObj.toString() : "";
        Object roomObj = request.getAttribute("doctorRoom") != null
                ? request.getAttribute("doctorRoom")
                : request.getAttribute("room");
        String defaultRoom = roomObj != null ? roomObj.toString() : "";
    %>

    <div class="topbar">
        <div>
            <h2>Available Slots - <%= View.escape(doctorName) %></h2>
            <div class="meta">
                <%= View.escape(request.getAttribute("doctorSpecialty")) %>
                | Room <%= View.escape(defaultRoom) %>
                | <%= View.escape(request.getAttribute("doctorFee")) %>
            </div>
        </div>
        <a href="<%= ctx %>/index" class="btn">Back to Doctors</a>
    </div>

    <%
        Map<String, List<?>> slotsByDate = (Map<String, List<?>>) request.getAttribute("slotsByDate");

        if (slotsByDate == null || slotsByDate.isEmpty()) {
    %>
        <div class="empty">No available slots found for this doctor.</div>
    <%
        } else {
            for (Map.Entry<String, List<?>> day : slotsByDate.entrySet()) {
                String slotDate = day.getKey() != null ? day.getKey() : "";
                List<?> daySlots = day.getValue();
    %>
        <div class="date-group">
            <div class="date-title"><%= View.escape(slotDate) %></div>
            <div class="slots-wrap">
                <%
                    if (daySlots != null) {
                        for (Object slotObj : daySlots) {
                            String timeLabel = "";
                            String slotId = "";
                            String startTime = "";
                            String slotRoom = defaultRoom;

                            if (slotObj instanceof Map) {
                                Map<?, ?> slot = (Map<?, ?>) slotObj;
                                Object timeLabelObj = slot.get("timeLabel");
                                if (timeLabelObj == null) {
                                    timeLabelObj = slot.get("start_time");
                                }
                                timeLabel = timeLabelObj != null ? timeLabelObj.toString() : "";

                                Object slotIdObj = slot.get("slot_id") != null ? slot.get("slot_id") : slot.get("id");
                                if (slotIdObj == null) {
                                    slotIdObj = slot.get("slotId");
                                }
                                slotId = slotIdObj != null ? slotIdObj.toString() : "";

                                Object startTimeObj = slot.get("start_time") != null ? slot.get("start_time") : timeLabel;
                                startTime = startTimeObj != null ? startTimeObj.toString() : "";

                                Object slotRoomObj = slot.get("room");
                                if (slotRoomObj != null && !slotRoomObj.toString().isEmpty()) {
                                    slotRoom = slotRoomObj.toString();
                                }
                            } else if (slotObj != null) {
                                timeLabel = slotObj.toString();
                                startTime = timeLabel;
                            }
                %>
                    <form action="<%= ctx %>/book" method="get" class="slot-form">
                        <input type="hidden" name="doctor_id" value="<%= View.escape(doctorId) %>">
                        <input type="hidden" name="doctor_name" value="<%= View.escape(doctorName) %>">
                        <input type="hidden" name="room" value="<%= View.escape(slotRoom) %>">
                        <input type="hidden" name="slot_id" value="<%= View.escape(slotId) %>">
                        <input type="hidden" name="slot_date" value="<%= View.escape(slotDate) %>">
                        <input type="hidden" name="start_time" value="<%= View.escape(startTime) %>">
                        <button type="submit" class="slot-btn"><%= View.escape(timeLabel) %> — Book</button>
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