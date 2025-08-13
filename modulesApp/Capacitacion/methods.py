from ..App.models import ConfTablasConfiguracion,AppPublico
from ..Capacitacion.models import Estructuraprograma, capacitacion_ActSesiones_programar, capacitacion_Actividad_Sesiones, capacitacion_Actividad_leccion, capacitacion_Actividad_tareas, capacitacion_ComponentesActividades, capacitacion_EvaluacionesPreguntas, capacitacion_EvaluacionesPreguntasOpciones, capacitacion_LeccionPaginas, capacitacion_Recursos,capacitacion_componentesXestructura,componentesFormacion,capacitacion_Tag,capacitacion_TagRecurso,capacitacion_componentesPrerequisitos,EscalasEvaluaciones,capacitacion_ActividadEvaluaciones,capacitacion_EvaluacionesBloques,capacitacion_ActividadesTiempoReal,capacitacion_Examenes,capacitacion_ExamenesResultado,capacitacion_NotificacionesMensajesXactividad,capacitacion_HistoricoActividades
from ..Organizational_network.models import nodos_grupos,nodos_gruposIntegrantes,nodos_PlanFormacion
from ..Comunication.models import Comunication_MsjPredeterminado,Boletin_Info,notificaciones 
from modulesApp.App.models import ConfSettings,ConfSettings_Atributo
from django.db.models.aggregates import Count
import time, json
from datetime import date
import datetime
import random
from django.utils import timezone
from datetime import timedelta

def finalizar_componente(usuario,estructura):   
    nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=usuario)
    print(nodosuser)
    componente=capacitacion_componentesXestructura.objects.get(pk=estructura).fk_componetesformacion
    actividades=capacitacion_ComponentesActividades.objects.filter(fk_componenteformacion=componente)
    visto=capacitacion_ActividadesTiempoReal.objects.filter(fk_componenteActividades__fk_componenteformacion=componente,culminado=1,fk_nodo_Grupo_integrantes=nodosuser).values('fk_componenteActividades__fk_componenteformacion').annotate(lecciones=Count('fk_componenteActividades'))           
    
    cantidades=actividades.count()
    print(cantidades)
    _isFree = False
    if visto.exists():
       for vistos in visto:
           print(vistos['lecciones'])
           if cantidades == vistos['lecciones']:
              _isFree= True
    print(_isFree)       
    return _isFree  
def verifylast(asti):
    
    tema=asti.fk_ActividadEvaluaciones.fk_componenteActividad.fk_componenteformacion
    ultimo=capacitacion_ComponentesActividades.objects.filter(fk_componenteformacion=tema).order_by('-orden_presentacion')
    print(ultimo)
    if ultimo.exists():
       ultimo[0]
         
    return ultimo[0] 
def verifylastactividad(asti):
    
    tema=capacitacion_ComponentesActividades.objects.get(pk=asti).fk_componenteformacion
    ultimo=capacitacion_ComponentesActividades.objects.filter(fk_componenteformacion=tema).order_by('-orden_presentacion')
    print(ultimo)
    if ultimo.exists():
       ultimo[0].pk
         
    return ultimo[0].pk   
def week(topico, usuario,ultimo):
    print('entrooo')
    print(ultimo)
    rol=usuario.fk_rol_usuario
    userpu= AppPublico.objects.get(user_id=usuario)
    rango=ConfSettings_Atributo.objects.get(valor_setting='avance_temas')   
    datos=json.loads(rango.rangovalor_setting)
    nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=userpu) 
    date =datetime.datetime.now()
    start_week = date - datetime.timedelta(date.weekday())
    em=datetime.timedelta(date.weekday())
    end_week = start_week + datetime.timedelta(6)
    mydate = end_week - timedelta(days=6)
    mydate = mydate.replace(hour=00,minute=00,second=00, microsecond=00000)
      
    _isFree = False
    if str(rol) == 'Estudiante' or str(rol) == 'Interesado':
      if rango.status_setting == 1:    
         semanatest=capacitacion_Examenes.objects.filter(fk_nodo_Grupo_integrantes=nodosuser,fecha_final__gte=mydate) 
         print(semanatest)
         print(datos['max'])
         if semanatest.exists():
            print('simanates')    
            if semanatest.count() >= int(datos['max']):
               ultimo_ver=semanatest.order_by('-fk_ActividadEvaluaciones__fk_componenteActividad__fk_componenteformacion__orden_presentacion')    
               print(ultimo_ver[0].fk_ActividadEvaluaciones.fk_componenteActividad.fk_componenteformacion.orden_presentacion)
               ultima_ast=capacitacion_ComponentesActividades.objects.filter(fk_componenteformacion=ultimo_ver[0].fk_ActividadEvaluaciones.fk_componenteActividad.fk_componenteformacion).order_by('-orden_presentacion')[0].pk
               print('ultima_ast')
               print( ultima_ast)
               if ultimo.pk == ultima_ast:
                  print('igualitos')
                  print(ultimo.pk)
                  _isFree = False
               else:
                  _isFree = True                
            else: 
             _isFree = True   
         else: 
           _isFree = True       
          
      else: 
       _isFree = True          
    else:
        _isFree = True
    return _isFree


def weekend(topico, usuario):
    print('koal')
    print(topico)
    rol=usuario.fk_rol_usuario
    userpu= AppPublico.objects.get(user_id=usuario)    
    nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=userpu)
    rango=ConfSettings_Atributo.objects.get(valor_setting='avance_temas')   
    datos=json.loads(rango.rangovalor_setting)
    date =datetime.datetime.now()
    start_week = date - datetime.timedelta(date.weekday())
    em=datetime.timedelta(date.weekday())
    end_week = start_week + datetime.timedelta(6)
    mydate = end_week - timedelta(days=6)
    mydate = mydate.replace(hour=00,minute=00,second=00, microsecond=00000)
    
    _isFree = False
    if str(rol) == 'Estudiante' or str(rol) == 'Interesado':
       semanatest=capacitacion_Examenes.objects.filter(fk_nodo_Grupo_integrantes=nodosuser,fecha_final__gte=mydate) 
       print(semanatest.count())
       print(datos['max'])
       if semanatest.exists():
          if semanatest.count() >= int(datos['max']):
            _isFree = False
          else:
              orden_anterior = topico.orden_presentacion - 1 
       
              topico_anterior = nodos_PlanFormacion.objects.filter(fk_gruponodo=2, orden_presentacion=orden_anterior)
      
              if topico_anterior.exists():
                 lista_examenes=capacitacion_ActividadEvaluaciones.objects.filter(fk_componenteActividad__fk_componenteformacion=topico_anterior[0].fk_componentesXestructura.fk_componetesformacion) 
                 print('huuyi')
                 if lista_examenes.exists():
                    print('no')        
                    for test in lista_examenes:
                
                        actividad = test.id_ActividadEvaluaciones
                 
                        test_aprobados = capacitacion_Examenes.objects.filter(fk_nodo_Grupo_integrantes_id=nodosuser.pk,fk_ActividadEvaluaciones_id=actividad,puntuacion_obtenida__gte=test.calificacion_aprobar)
                        print(test_aprobados)
                        if test_aprobados.exists():
                           _isFree=True
                        else:
                    
                           return False
                 else:
                   _isFree = False  
              else:
                _isFree = True          
    
       else:    
          orden_anterior = topico.orden_presentacion - 1 
       
          topico_anterior = nodos_PlanFormacion.objects.filter(fk_gruponodo=2, orden_presentacion=orden_anterior)
      
          if topico_anterior.exists():
             lista_examenes=capacitacion_ActividadEvaluaciones.objects.filter(fk_componenteActividad__fk_componenteformacion=topico_anterior[0].fk_componentesXestructura.fk_componetesformacion) 
             print('huuyi')
             if lista_examenes.exists():
                print('no')        
                for test in lista_examenes:
                
                    actividad = test.id_ActividadEvaluaciones
                 
                    test_aprobados = capacitacion_Examenes.objects.filter(fk_nodo_Grupo_integrantes_id=nodosuser.pk,fk_ActividadEvaluaciones_id=actividad,puntuacion_obtenida__gte=test.calificacion_aprobar)
                    print(test_aprobados)
                    if test_aprobados.exists():
                       _isFree=True
                    else:
                    
                       return False
             else:
               _isFree = False  
          else:
             _isFree = True          
       print(_isFree)      
    return _isFree 
def jsons(datos):
  if datos==None or datos=="" or datos=={}:
    return ""
  tlf=None
  data = json.loads(datos)

  
  if data==None or data=="" or data=={}:
      return ""
  if   'datos_resumen' in data :
     return data['datos_resumen'][0]['tema']
  else:
      return ""
def create_notifiacaciones(dirigido,tipo,titulo,mensaje,url,nivel,modalidad): 
    Pub_notify=notificaciones()
    if tipo == "1":
       visto=[]
       objvisto={}
       vistos = {}
       objvisto["especifico"]= dirigido          
       visto.append(objvisto or 0)
       vistos['datos_resumen']=visto  
       vision=json.dumps(vistos) 
       Pub_notify.destinatario=vision 
    elif tipo == "2":
       visto=[]
       objvisto={}
       vistos = {}
       objvisto["general"]= dirigido         
       visto.append(objvisto or 0)
       vistos['datos_resumen']=visto  
       vision=json.dumps(vistos) 
       Pub_notify.destinatario=vision 
    elif tipo == "3":
       visto=[]
       objvisto={}
       vistos = {}
       objvisto["nodo"]=dirigido          
       visto.append(objvisto or 0)
       vistos['datos_resumen']=visto  
       vision=json.dumps(vistos) 
       Pub_notify.destinatario=vision     
    Pub_notify.titulo_notificacion=titulo
    Pub_notify.descripcion_texto=mensaje
    Pub_notify.url_anexo=url                       
    Pub_notify.tipo_mensaje=tipo
    Pub_notify.flag_mensaje=nivel
    Pub_notify.fecha_notificacion=datetime.datetime.now()
    Pub_notify.fk_public_remitente_id=1
    Pub_notify.marca_eliminar="1"         
    Pub_notify.fk_modalidad_notificacion=ConfTablasConfiguracion.objects.get(valor_elemento=modalidad)
    Pub_notify.request_response=0 
    Pub_notify.save()
 