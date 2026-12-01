CREATE USER 'clinic_user'@'localhost'
IDENTIFIED BY 'YOUR_PASSWORD';

GRANT SELECT, INSERT, UPDATE
ON clinic_system.*
TO 'clinic_user'@'localhost';

FLUSH PRIVILEGES;