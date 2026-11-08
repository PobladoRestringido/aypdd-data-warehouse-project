-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: financial_dw
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `dim_asset`
--

DROP TABLE IF EXISTS `dim_asset`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_asset` (
  `asset_key` int unsigned NOT NULL AUTO_INCREMENT,
  `asset_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ticker` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `asset_class` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `sub_asset_class` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `currency_listed` char(3) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `creation_date` date DEFAULT NULL,
  `vehicle_type` varchar(60) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `replication_method` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `distribution_policy` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `bolsa_domicile` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `country_domicile` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `region_domicile` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `continent_domicile` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `development_domicile` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `spain_exposure` decimal(7,4) DEFAULT NULL,
  `china_exposure` decimal(7,4) DEFAULT NULL,
  `us_exposure` decimal(7,4) DEFAULT NULL,
  `japan_exposure` decimal(7,4) DEFAULT NULL,
  `canada_exposure` decimal(7,4) DEFAULT NULL,
  `america_exposure` decimal(7,4) DEFAULT NULL,
  `asia_exposure` decimal(7,4) DEFAULT NULL,
  `europe_exposure` decimal(7,4) DEFAULT NULL,
  `developed_exposure` decimal(7,4) DEFAULT NULL,
  `emerging_exposure` decimal(7,4) DEFAULT NULL,
  `is_global` tinyint(1) DEFAULT NULL,
  `is_commodity` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`asset_key`),
  UNIQUE KEY `uq_asset_id` (`asset_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_asset`
--

LOCK TABLES `dim_asset` WRITE;
/*!40000 ALTER TABLE `dim_asset` DISABLE KEYS */;
/*!40000 ALTER TABLE `dim_asset` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dim_date`
--

DROP TABLE IF EXISTS `dim_date`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_date` (
  `date_key` int unsigned NOT NULL AUTO_INCREMENT,
  `day` int NOT NULL,
  `week_day` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `month` tinyint unsigned NOT NULL,
  `quarter` tinyint unsigned NOT NULL,
  `year` smallint unsigned NOT NULL,
  PRIMARY KEY (`date_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_date`
--

LOCK TABLES `dim_date` WRITE;
/*!40000 ALTER TABLE `dim_date` DISABLE KEYS */;
/*!40000 ALTER TABLE `dim_date` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dim_geography_of_analysis`
--

DROP TABLE IF EXISTS `dim_geography_of_analysis`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dim_geography_of_analysis` (
  `geography_key` int unsigned NOT NULL AUTO_INCREMENT,
  `country` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `region` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `continent` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `development` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`geography_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dim_geography_of_analysis`
--

LOCK TABLES `dim_geography_of_analysis` WRITE;
/*!40000 ALTER TABLE `dim_geography_of_analysis` DISABLE KEYS */;
/*!40000 ALTER TABLE `dim_geography_of_analysis` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fact_asset_performace`
--

DROP TABLE IF EXISTS `fact_asset_performace`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fact_asset_performace` (
  `date_key` int unsigned NOT NULL,
  `asset_key` int unsigned NOT NULL,
  `geography_key` int unsigned NOT NULL,
  `close_price` decimal(24,10) DEFAULT NULL,
  `trading_volume` decimal(30,8) DEFAULT NULL,
  PRIMARY KEY (`date_key`,`asset_key`,`geography_key`),
  KEY `idx_2_asset_key` (`asset_key`),
  KEY `idx_3_geography_key` (`geography_key`),
  CONSTRAINT `fk_1` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_2` FOREIGN KEY (`asset_key`) REFERENCES `dim_asset` (`asset_key`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_3` FOREIGN KEY (`geography_key`) REFERENCES `dim_geography_of_analysis` (`geography_key`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fact_asset_performace`
--

LOCK TABLES `fact_asset_performace` WRITE;
/*!40000 ALTER TABLE `fact_asset_performace` DISABLE KEYS */;
/*!40000 ALTER TABLE `fact_asset_performace` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fact_macro_observations`
--

DROP TABLE IF EXISTS `fact_macro_observations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fact_macro_observations` (
  `date_key` int unsigned NOT NULL,
  `geography_key` int unsigned NOT NULL,
  `VIX_level` decimal(24,8) DEFAULT NULL,
  `CPI_level` decimal(24,8) DEFAULT NULL,
  `policy_rate` decimal(24,8) DEFAULT NULL,
  `unemployment_level` decimal(24,8) DEFAULT NULL,
  `GDP` decimal(24,8) DEFAULT NULL,
  `CAPE` decimal(24,8) DEFAULT NULL,
  PRIMARY KEY (`date_key`,`geography_key`),
  KEY `idx_5_geography_key` (`geography_key`),
  CONSTRAINT `fk_4` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_5` FOREIGN KEY (`geography_key`) REFERENCES `dim_geography_of_analysis` (`geography_key`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fact_macro_observations`
--

LOCK TABLES `fact_macro_observations` WRITE;
/*!40000 ALTER TABLE `fact_macro_observations` DISABLE KEYS */;
/*!40000 ALTER TABLE `fact_macro_observations` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-08 16:01:18
