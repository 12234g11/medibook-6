<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="com.medibook.webapp.util.ConfigUtil"%>
<%@page import="com.medibook.webapp.util.View"%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><%= ConfigUtil.getClinicName() %> - Patient Registration</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; padding: 40px; }
        .card { max-width: 460px; margin: auto; background: #fff; padding: 28px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
        h2 { margin-top: 0; color: #1f2937; }
        .field { margin-bottom: 16px; }
        label { display: block; margin-bottom: 6px; font-weight: bold; color: #374151; }
        input, select { width: 100%; padding: 10px; border: 1px solid #d1d5db; border-radius: 6px; box-sizing: border-box; }
        button { width: 100%; padding: 11px; background: #2563eb; color: #fff; border: none; border-radius: 6px; font-size: 15px; cursor: pointer; }
        button:hover { background: #1d4ed8; }
        .error { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; padding: 10px 12px; border-radius: 6px; margin-bottom: 16px; }
        .footer-link { margin-top: 16px; text-align: center; font-size: 14px; }
        .footer-link a { color: #2563eb; text-decoration: none; }
    </style>
</head>
<body>
<div class="card">
    <h2>Create Your <%= ConfigUtil.getClinicName() %> Account</h2>

    <%
        String errorMessage = (String) request.getAttribute("errorMessage");
        if (errorMessage != null && !errorMessage.isEmpty()) {
    %>
        <div class="error"><%= View.escape(errorMessage) %></div>
    <%
        }
    %>

    <form method="post" action="register">
        <div class="field">
            <label for="name">Full Name</label>
            <input type="text" id="name" name="name" maxlength="100" required>
        </div>
        <div class="field">
            <label for="email">Email</label>
            <input type="email" id="email" name="email" maxlength="100" required>
        </div>
        <div class="field">
            <label for="phone">Phone (11 digits, starting with 01)</label>
            <input type="text" id="phone" name="phone" required>
        </div>
        <div class="field">
            <label for="password">Password (at least 6 characters)</label>
            <input type="password" id="password" name="password" required>
        </div>
        <div class="field">
            <label for="insurance_plan_code">Insurance Plan</label>
            <select id="insurance_plan_code" name="insurance_plan_code">
                <option value="">None</option>
                <option value="BASIC">BASIC</option>
                <option value="GOLD">GOLD</option>
                <option value="STAFF">STAFF</option>
            </select>
        </div>
        <button type="submit">Register</button>
    </form>

    <div class="footer-link">
        Already have an account? <a href="login">Sign in</a>
    </div>
</div>
</body>
</html>