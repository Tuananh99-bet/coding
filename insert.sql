INSERT INTO Users(UserID,UserName,Age) VALUES
('b3','Tam',16),('c9','Bao',20),('d1','Loc',11),
('a8','Giang',22),('h2','Khang',13),('t4','Hieu',40);

INSERT INTO Channels(ChannelID,SubscriberCount,Name) VALUES
('c21',3000,'NoSleep-VN'),('c22',10000,'DaftPunk'),('c23',100000000,'Avicii'),
('c24',5000000,'Alex Warren'),('c25',187000000,'Glass Animals'),
('c26',13600000,'Oliver Tree'),('c27',3000000,'7clouds');

INSERT INTO Subscriptions(UserID,ChannelID,SubscriberDate) VALUES
('e1','d1','10pm'),('e2','d2','9pm'),('e3','d3','8pm'),
('e4','d4','7pm'),('e5','d5','6pm');

INSERT INTO Videos(VideoID,ChannelID,Title,ViewerCount,PublishDay) VALUES
