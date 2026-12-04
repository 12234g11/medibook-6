CREATE USER 'clinic_user'@'localhost'
IDENTIFIED BY 'your_local_password';

GRANT SELECT, INSERT, UPDATE
ON clinic_system.*
TO 'clinic_user'@'localhost';

FLUSH PRIVILEGES;