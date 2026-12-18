<%@page contentType="text/html" pageEncoding="UTF-8" session="false"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<%
    String message = (String) request.getAttribute("errorMessage");
    if (message == null) {
        Integer status = (Integer) request.getAttribute("jakarta.servlet.error.status_code");
        message = status != null && status == 404
                ? "The page you asked for was not found."
                : "Something went wrong. Please try again.";
    }
    String backPath = (String) request.getAttribute("backPath");
    if (backPath == null) {
        backPath = "/index";
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><%= ConfigUtil.getClinicName() %> - Error</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 40px; color: #1f2937; }
        .card { max-width: 460px; margin: auto; background: #fff; padding: 28px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
        h2 { margin-top: 0; }
        .error { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; padding: 12px 16px; border-radius: 8px; margin-bottom: 18px; }
        a { color: #2563eb; text-decoration: none; }
    </style>
</head>
<body>
<div class="card">
    <h2><%= ConfigUtil.getClinicName() %></h2>
    <div class="error"><%= View.escape(message) %></div>
    <a href="<%= View.escape(request.getContextPath() + backPath) %>">Go back</a>
</div>
</body>
</html>
