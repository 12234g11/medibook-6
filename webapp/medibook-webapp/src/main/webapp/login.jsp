<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><%= ConfigUtil.getClinicName() %> - Patient Login</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 40px; }
        .card { max-width: 440px; margin: auto; background: #fff; padding: 28px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
        h2 { margin-top: 0; color: #1f2937; }
        .field { margin-bottom: 16px; }
        label { display: block; margin-bottom: 6px; font-weight: bold; color: #374151; }
        input { width: 100%; padding: 10px; border: 1px solid #d1d5db; border-radius: 6px; box-sizing: border-box; }
        button { width: 100%; padding: 11px; background: #2563eb; color: #fff; border: none; border-radius: 6px; font-size: 15px; cursor: pointer; }
        button:hover { background: #1d4ed8; }
        .error { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; padding: 10px 12px; border-radius: 6px; margin-bottom: 16px; }
        .info { background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; padding: 10px 12px; border-radius: 6px; margin-bottom: 16px; }
        .footer-link { margin-top: 16px; text-align: center; font-size: 14px; }
        .footer-link a { color: #2563eb; text-decoration: none; }
    </style>
</head>
<body>
<div class="card">
    <h2>Sign In to <%= ConfigUtil.getClinicName() %></h2>

    <%
        if ("1".equals(request.getParameter("registered"))) {
    %>
        <div class="info">Account created successfully. Please sign in.</div>
    <%
        }
        String errorMessage = (String) request.getAttribute("errorMessage");
        if (errorMessage != null && !errorMessage.isEmpty()) {
    %>
        <div class="error"><%= View.escape(errorMessage) %></div>
    <%
        }
    %>

    <form method="post" action="<%= request.getContextPath() %>/login">
        <div class="field">
            <label for="email">Email</label>
            <input type="email" id="email" name="email" required
                   value="<%= View.escape(request.getAttribute("email")) %>">
        </div>
        <div class="field">
            <label for="password">Password</label>
            <input type="password" id="password" name="password" required>
        </div>
        <button type="submit">Login</button>
    </form>

    <div class="footer-link">
        New patient? <a href="<%= request.getContextPath() %>/register">Create an account</a>
    </div>
</div>
</body>
</html>
