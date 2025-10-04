       IDENTIFICATION DIVISION.
       PROGRAM-ID. RECORDPLAY.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  USER1.
           05  FIRSTNAME PIC A(32).
           05  LASTNAME PIC A(32).
           05  AGE PIC 9(2).
           05  DESCRIPTION PIC X(64).
       01  FULLNAME PIC X(65).

       PROCEDURE DIVISION.
           MOVE "Avery" TO FIRSTNAME OF USER1.
           MOVE "Howard" TO LASTNAME OF USER1.
           MOVE 25 TO AGE OF USER1.
           MOVE "Software Developer" TO DESCRIPTION OF USER1.
           
           DISPLAY "Full Name: " FUNCTION CONCATENATE(
             FUNCTION TRIM(FIRSTNAME OF USER1),
             " ",
             FUNCTION TRIM(LASTNAME OF USER1)
           ).
           DISPLAY "Name: " FIRSTNAME OF USER1 " " LASTNAME OF USER1.
           DISPLAY "Age: " AGE OF USER1.
           DISPLAY "Description: " DESCRIPTION OF USER1.
           STOP RUN.
