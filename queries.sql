-- 1. add test users
INSERT INTO users (name) VALUES ('sam'), ('Emmanuel');

-- 2. add a test conversation
INSERT INTO conversations (user_id, title) VALUES (1, 'First chat');

-- 3. add two test messages
INSERT INTO messages (conversation_id, role, content) VALUES
  (1, 'user', 'Hello!'),
  (1, 'assistant', 'Hi sam, how can I help?');

-- 4. add a test note
INSERT INTO notes (user_id, content, due_date)
VALUES (1, 'Revise SQL joins', '2026-11-24');

-- 5. all users
SELECT * FROM users;

-- 6. messages of conversation 1
SELECT role, content FROM messages WHERE conversation_id = 1;

-- 7. notes not done yet
SELECT content, due_date FROM notes WHERE done = 0;

-- 8. JOIN: each message with the name of its user
SELECT u.name, m.role, m.content
FROM messages m
JOIN conversations c ON m.conversation_id = c.id
JOIN users u ON c.user_id = u.id
WHERE u.name = 'sam';

-- 9. LEFT JOIN + GROUP BY: number of conversations per user
SELECT u.name, COUNT(c.id) AS nb
FROM users u
LEFT JOIN conversations c ON c.user_id = u.id
GROUP BY u.id;

-- 10. GROUP BY: number of messages per role
SELECT role, COUNT(*) AS total
FROM messages
GROUP BY role;

-- 11. GROUP BY: number of messages per day
SELECT DATE(created_at) AS day, COUNT(*) AS total
FROM messages
GROUP BY day
ORDER BY day;