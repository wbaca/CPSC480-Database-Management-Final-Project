-- MySQL dump 10.13  Distrib 26.10.0, for macos15 (arm64)
--
-- Host: localhost    Database: restaurant_order_inventory
-- ------------------------------------------------------
-- Server version	26.10.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
SET @MYSQLDUMP_TEMP_LOG_BIN = @@SESSION.SQL_LOG_BIN;
SET @@SESSION.SQL_LOG_BIN= 0;

--
-- GTID state at the beginning of the backup 
--

SET @@GLOBAL.GTID_PURGED=/*!80000 '+'*/ '0673f790-d25b-11f1-8eb4-81e3ef033e31:1-78';

--
-- Table structure for table `category`
--

DROP TABLE IF EXISTS `category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `category` (
  `CategoryId` int NOT NULL AUTO_INCREMENT,
  `Name` varchar(30) NOT NULL,
  PRIMARY KEY (`CategoryId`),
  UNIQUE KEY `Name` (`Name`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `category`
--

LOCK TABLES `category` WRITE;
/*!40000 ALTER TABLE `category` DISABLE KEYS */;
INSERT INTO `category` VALUES (1,'Appetizer'),(3,'Beverage'),(4,'Dessert'),(2,'Entree');
/*!40000 ALTER TABLE `category` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `customer`
--

DROP TABLE IF EXISTS `customer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `customer` (
  `CustomerId` int NOT NULL AUTO_INCREMENT,
  `Email` varchar(60) NOT NULL,
  `Name` varchar(60) NOT NULL,
  `Phone` varchar(15) DEFAULT NULL,
  `IsActive` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`CustomerId`),
  UNIQUE KEY `Email` (`Email`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customer`
--

LOCK TABLES `customer` WRITE;
/*!40000 ALTER TABLE `customer` DISABLE KEYS */;
INSERT INTO `customer` VALUES (1,'ava.reed@example.com','Ava Reed','714-555-0101',1),(2,'jordan.lee@example.com','Jordan Lee','714-555-0102',1),(3,'taylor.chen@example.com','Taylor Chen',NULL,1);
/*!40000 ALTER TABLE `customer` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ingredient`
--

DROP TABLE IF EXISTS `ingredient`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ingredient` (
  `IngredientId` int NOT NULL AUTO_INCREMENT,
  `SupplierId` int NOT NULL,
  `Name` varchar(40) NOT NULL,
  `QtyInStock` decimal(8,2) NOT NULL DEFAULT '0.00',
  `Unit` varchar(10) NOT NULL,
  `ReorderLevel` decimal(8,2) NOT NULL DEFAULT '0.00',
  PRIMARY KEY (`IngredientId`),
  UNIQUE KEY `Name` (`Name`),
  KEY `SupplierId` (`SupplierId`),
  CONSTRAINT `ingredient_ibfk_1` FOREIGN KEY (`SupplierId`) REFERENCES `supplier` (`SupplierId`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `ingredient_chk_1` CHECK ((`QtyInStock` >= 0)),
  CONSTRAINT `ingredient_chk_2` CHECK ((`ReorderLevel` >= 0)),
  CONSTRAINT `ingredient_chk_3` CHECK ((char_length(trim(`Unit`)) > 0))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ingredient`
--

LOCK TABLES `ingredient` WRITE;
/*!40000 ALTER TABLE `ingredient` DISABLE KEYS */;
INSERT INTO `ingredient` VALUES (1,1,'Lettuce',3500.00,'g',500.00),(2,1,'Tomato',2400.00,'g',400.00),(3,2,'Chicken breast',2800.00,'g',600.00),(4,3,'Rice',5000.00,'g',800.00),(5,3,'Tea concentrate',3600.00,'ml',500.00),(6,3,'Sugar',250.00,'g',300.00),(7,1,'Lemon',1000.00,'g',200.00),(8,3,'Flour',3000.00,'g',450.00),(9,3,'Vegetable broth',900.00,'ml',1000.00),(10,3,'Olive oil',1500.00,'ml',250.00);
/*!40000 ALTER TABLE `ingredient` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `item_ingredient`
--

DROP TABLE IF EXISTS `item_ingredient`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `item_ingredient` (
  `MenuItemId` int NOT NULL,
  `IngredientId` int NOT NULL,
  `QtyNeeded` decimal(8,2) NOT NULL,
  PRIMARY KEY (`MenuItemId`,`IngredientId`),
  KEY `IngredientId` (`IngredientId`),
  CONSTRAINT `item_ingredient_ibfk_1` FOREIGN KEY (`MenuItemId`) REFERENCES `menu_item` (`MenuItemId`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `item_ingredient_ibfk_2` FOREIGN KEY (`IngredientId`) REFERENCES `ingredient` (`IngredientId`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `item_ingredient_chk_1` CHECK ((`QtyNeeded` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `item_ingredient`
--

LOCK TABLES `item_ingredient` WRITE;
/*!40000 ALTER TABLE `item_ingredient` DISABLE KEYS */;
INSERT INTO `item_ingredient` VALUES (1,1,110.00),(1,2,75.00),(1,10,12.00),(2,2,45.00),(2,3,160.00),(2,4,200.00),(3,5,100.00),(3,6,18.00),(4,2,150.00),(4,9,300.00),(5,6,40.00),(5,7,55.00),(5,8,80.00);
/*!40000 ALTER TABLE `item_ingredient` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `menu_item`
--

DROP TABLE IF EXISTS `menu_item`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu_item` (
  `MenuItemId` int NOT NULL AUTO_INCREMENT,
  `CategoryId` int NOT NULL,
  `Name` varchar(60) NOT NULL,
  `Price` decimal(6,2) NOT NULL,
  `IsAvailable` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`MenuItemId`),
  UNIQUE KEY `Name` (`Name`),
  KEY `CategoryId` (`CategoryId`),
  CONSTRAINT `menu_item_ibfk_1` FOREIGN KEY (`CategoryId`) REFERENCES `category` (`CategoryId`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `menu_item_chk_1` CHECK ((`Price` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `menu_item`
--

LOCK TABLES `menu_item` WRITE;
/*!40000 ALTER TABLE `menu_item` DISABLE KEYS */;
INSERT INTO `menu_item` VALUES (1,1,'Garden Salad',8.50,1),(2,2,'Chicken Rice Bowl',14.00,1),(3,3,'Iced Tea',3.50,1),(4,1,'Tomato Soup',6.50,1),(5,4,'Lemon Bar',4.00,1);
/*!40000 ALTER TABLE `menu_item` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_item`
--

DROP TABLE IF EXISTS `order_item`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_item` (
  `OrderId` int NOT NULL,
  `MenuItemId` int NOT NULL,
  `Quantity` int NOT NULL,
  `PriceAtOrder` decimal(6,2) NOT NULL,
  PRIMARY KEY (`OrderId`,`MenuItemId`),
  KEY `MenuItemId` (`MenuItemId`),
  CONSTRAINT `order_item_ibfk_1` FOREIGN KEY (`OrderId`) REFERENCES `orders` (`OrderId`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `order_item_ibfk_2` FOREIGN KEY (`MenuItemId`) REFERENCES `menu_item` (`MenuItemId`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `order_item_chk_1` CHECK ((`Quantity` > 0)),
  CONSTRAINT `order_item_chk_2` CHECK ((`PriceAtOrder` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_item`
--

LOCK TABLES `order_item` WRITE;
/*!40000 ALTER TABLE `order_item` DISABLE KEYS */;
INSERT INTO `order_item` VALUES (1,1,2,8.50),(1,3,2,3.50),(2,2,1,14.00),(2,4,1,6.50),(3,4,1,6.50),(3,5,2,4.00),(4,1,1,8.50),(4,2,1,14.00);
/*!40000 ALTER TABLE `order_item` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `OrderId` int NOT NULL AUTO_INCREMENT,
  `CustomerId` int DEFAULT NULL,
  `OrderDate` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `Status` varchar(20) NOT NULL DEFAULT 'Open',
  `TableNumber` int DEFAULT NULL,
  PRIMARY KEY (`OrderId`),
  KEY `CustomerId` (`CustomerId`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`CustomerId`) REFERENCES `customer` (`CustomerId`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `orders_chk_1` CHECK ((`Status` in (_utf8mb4'Open',_utf8mb4'Completed',_utf8mb4'Voided'))),
  CONSTRAINT `orders_chk_2` CHECK (((`TableNumber` is null) or (`TableNumber` > 0)))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,1,'2026-11-24 12:12:00','Completed',3),(2,2,'2026-11-24 13:30:00','Completed',NULL),(3,NULL,'2026-11-25 11:05:00','Open',7),(4,3,'2026-11-25 18:20:00','Completed',4);
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `supplier`
--

DROP TABLE IF EXISTS `supplier`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `supplier` (
  `SupplierId` int NOT NULL AUTO_INCREMENT,
  `Name` varchar(60) NOT NULL,
  `ContactEmail` varchar(60) DEFAULT NULL,
  `Phone` varchar(15) DEFAULT NULL,
  `IsActive` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`SupplierId`),
  UNIQUE KEY `Name` (`Name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `supplier`
--

LOCK TABLES `supplier` WRITE;
/*!40000 ALTER TABLE `supplier` DISABLE KEYS */;
INSERT INTO `supplier` VALUES (1,'Fresh Fields Produce','sales@freshfields.example','714-555-0201',1),(2,'Valley Protein Co','orders@valleyprotein.example','714-555-0202',1),(3,'Pacific Pantry','supply@pacificpantry.example','714-555-0203',1);
/*!40000 ALTER TABLE `supplier` ENABLE KEYS */;
UNLOCK TABLES;
SET @@SESSION.SQL_LOG_BIN = @MYSQLDUMP_TEMP_LOG_BIN;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-30 11:10:14
