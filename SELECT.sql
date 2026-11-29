SELECT * FROM Users;
SELECT UserName, Age FROM Users;
SELECT * FROM Users WHERE age > 18;
SELECT * FROM Videos WHERE ViewerCount >1000;
SELECT Title FROM Videos;
SELECT * FROM Videos  ORDER BY ViewerCount DESC ;
SELECT * FROM Videos ORDER BY ViewerCount DESC LIMIT 5;
SELECT * FROM Channels WHERE Name LIKE '%teach%';
SELECT * FROM Users WHERE Age BETWEEN 20 AND 25;
SELECT * FROM Videos WHERE PublishDay >= '2024-01-10'

SELECT Videos.Title,Users.UserName
FRom Subscriptions
JOIN Videos on Subscriptions.ChannelID = Videos.ChannelID
Join Users on Subscriptions.UserID = Users.UserID

SELECt Videos.Title, Channels.SubscriberCount
From Videos
Join Channels on Videos.ChannelID = Channels.ChannelID

SELECT *
FROM Users 
LEFT JOIN Subscriptions  ON Subscriptions.UserID = Subscriptions.UserID
WHERE Subscriptions.UserID IS NULL;
