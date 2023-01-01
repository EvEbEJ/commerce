# Flipp Q&A Website
---
# Video Demo:  <https://youtu.be/7xawohixDNo>
# Description:
This web application, dubbed "Flipp", is designed for online Q&A sessions.
A "host" can create a room, a Q&A session, and participants can log on with a unique code and a randomly generated passcode.
Participants have the ability to ask a question by filling out a simple form.
Users can register for an account, and their submissions undergo validation.
Upon logging in, users can create their own rooms and/or delete or view the rooms they already created.
# Files:
## *Server Side*
#### database.db
Database.db contains several tables:
- Comments
Stores the text content of each question, the id of the user who posted it, the id of the room where it was posted, the time it was posted, a key, and number of likes (which I did not implement yet)
- User
Stores each user's username and hashed password
- Manager
Created to link users who have admin permissions with the rooms over which they have control. This table stores the user's id, the room's id, a key, and the user's permissions (not implemented)
- Rooms
Stores name, code, passcode, and status (whether or not it's open; only open rooms can be accessed)
#### app.py
App.py sets the cookies (with one of Flask's built-in libraries), conducts SQLite database queries and actions through Python's sqlite3 library,
validates form submissions (including registering, logging in, asking questions, and deleting rooms, among others), and renders templates and static files.
Of note is the function controlling the user's homepage. After a user with admin permissions deletes a room, a cascading effect occurs, where every comment linking to that room, as well as the rows in the manager table linking to that room are deleted before the room is deleted.
## *Client Side*
### Templates
#### layout.html
Layout.html is the base template for the other HTML pages. It includes meta information about the page and links to Google Fonts, Bootstrap, and other static files. Also present is the navigation menu at the top of every page.
#### index.html
Index.html is a simple home-page with a form that asks for a room code.
#### auth/register.html
Register.html is a registration form where the user is prompted for a username, password, and a duplicate of the password for confirmation. The form is protected and validated both by client-side Javascript and server-side Python. Also supported is a real-time query using AJAX to confirm that the username inputted is unique. If the submission is valid, the server redirects the user to the login page and creates a new row with the username and a hashed password in the SQLite table for users. Otherwise, the user is taken back to the registration page and the specific error is shown.
#### auth/login.html
Login.html contains a form similar to that of register.html, prompting for a username and password. It is also validated both client-side and server-side. Upon submission, the server queries the database for a matching username and checks if the hashed passwords match. If they do, the user is redirected to the profile page (/me). Upon error, the user is taken back to the login page and the error is shown.
#### userpage.html
Userpage.html is a simple user profile page, where the user's username is displayed, as well as a form that creates a new room (through the server) upon submission and a table with all the rooms that the user has created in the past. The table contains each room's name (linking to that room), code, passcode, and an option to delete that room. When the user tries to delete a room, the webpage will present a confirmation alert.
#### passcode.html
Passcode.html is accessed through a form using the POST method (which should include a room's code). When a user arrives, the page first confirms with the server that a room exists in the database whose code is the one that the user inputted. The page itself if just a form with one input asking for the passcode of the room.
#### room.html
Room.html contains a form in which the user can submit a question (at least 5 words and more than 15 characters long), and if the user is logged in, will have the option to post with their username instead of the default (and admittedly creepy) 'Anonymous.' The page also shows all the questions that were asked before (sorted in order of time posted). The specific room is accessed by the cookie on the browser, which is more secure than using a unique link for each room.
#### 404.html
404.html is a simple page informing the user that the page he or she requested was not found. Although it's simple, it's much nicer than the default 404.
### Static Files
#### Images
Two png files with two renderings of the same logo for the site (one is used for the favicon while the other is displayed in the navbar)
#### styles.css
Includes most of the custom CSS styles for the HTML pages. However, most of the CSS styling is from Bootstrap.