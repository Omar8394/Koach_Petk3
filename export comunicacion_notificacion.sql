/*
SQLyog Professional v12.09 (64 bit)
MySQL - 8.0.18 : Database - koach_petk
*********************************************************************
*/

/*!40101 SET NAMES utf8 */;

/*!40101 SET SQL_MODE=''*/;

/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/`koach_petk` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `koach_petk`;

/*Table structure for table `comunication_notificaciones` */

DROP TABLE IF EXISTS `comunication_notificaciones`;

CREATE TABLE `comunication_notificaciones` (
  `id_public_notificaciones` int(11) NOT NULL AUTO_INCREMENT,
  `titulo_notificacion` longtext,
  `descripcion_texto` longtext,
  `url_anexo` longtext,
  `fecha_notificacion` date DEFAULT NULL,
  `tipo_mensaje` int(11) DEFAULT NULL COMMENT '1.- especifico 2.- general 3.- nodo',
  `flag_mensaje` int(11) DEFAULT NULL COMMENT '1.- verde 2.- amarillo advertencia 3.- rojo critico',
  `marca_eliminar` tinyint(1) DEFAULT NULL,
  `request_response` tinyint(1) DEFAULT NULL,
  `fk_modalid_notificacion_id` smallint(6) NOT NULL COMMENT 'modulo que envia: ej seguridad, perfil usuario capacitacion',
  `destinatario` text NOT NULL,
  `fk_public_remitente_id` smallint(6) NOT NULL,
  `marca_visto` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`id_public_notificaciones`),
  KEY `app_public_notificac_fk_modalid_notificac_cf3ab6fe_fk_app_tabla` (`fk_modalid_notificacion_id`)
) ENGINE=InnoDB AUTO_INCREMENT=278 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `comunication_notificaciones` */

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
