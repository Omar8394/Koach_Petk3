from django.http import HttpResponse
from django.template import loader
from .methods import create_mail, send_mail
from datetime import date
import datetime
import random
from django.utils import timezone
import json
from datetime import timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.template import loader
from django.http import HttpResponse, JsonResponse
import json, math
import os
import shutil
from core import settings
from django.core.files.storage import FileSystemStorage
from datetime import datetime
from django.core.paginator import Paginator
from .models import Boletin_Info,Entrenamiento_Post,Entrenamiento_Post_Envio_personas,Entrenamiento_Post_Envio,notificaciones,Papelera_notificaciones,Notificaciones_vistos_personas
from ..Capacitacion.models import Estructuraprograma,capacitacion_componentesXestructura,componentesFormacion
from ..App.models import ConfTablasConfiguracion,AppPublico
from .forms import BoletinForm
from django.contrib.auth.decorators import login_required
from ..Organizational_network.models import nodos_grupos ,nodos_gruposIntegrantes
from django.template.defaulttags import register
from django.db.models import Q

# from rest_framework.decorators import authentication_classes, permission_classes


# Create your views here.
@register.filter
def jsonspost(datos): 
   

  if datos==None or datos=="" or datos=={}:
    return ""
  tlf=None
  data = json.loads(datos)
  print(data['receptores'][0]['Nodos'])
  
  if data==None or data=="" or data=={}:
      return ""
  if   'receptores' in data :
     if data['receptores'][0]['Nodos']:
         return "Nodos"
     elif data['receptores'][0]['Publico']:
          return "Publico"
  else:
      return ""
@register.filter
def jsonnotifi(data,pub):
    datos=json.loads(data)
    print(data) 
    print(pub)
    nodointegrante=nodos_gruposIntegrantes.objects.filter(fk_public_id=pub)
    if nodointegrante.exists():
       if datos== None or datos=="" or datos=={}:
          return "" 
       if 'datos_resumen' in datos:
          if datos['datos_resumen'][0]['especifico']:
             print("hoal")  
             if str(nodointegrante[0].pk) == datos['datos_resumen'][0]['especifico']:
                print("aaqui voy") 
                return "si"
          elif datos['datos_resumen'][0]['general']:  
             return "general"
          elif datos['datos_resumen'][0]['nodo']: 
             return  str(datos['datos_resumen'][0]['nodo'])
          else:
            return ""
@register.filter
def jsonnotifitwo(data):
    datos=json.loads(data)
    print(data) 
    
    
    if datos== None or datos=="" or datos=={}:
        return "" 
    if 'datos_resumen' in datos:
       if "nodo" in datos['datos_resumen'][0]:
        if datos['datos_resumen'][0]['nodo']: 
            grupo=nodos_grupos.objects.get(pk=int(datos['datos_resumen'][0]['nodo']))
            return  grupo.Descripcion
        else:
            return ""        
# codigo para crear-actualizar-mostrar boletin-info
@register.filter
def jsonpublic(pub):
    integrante=""
    nodointegrante=nodos_gruposIntegrantes.objects.filter(fk_public_id=pub)
    if nodointegrante.exists():
       integrante=nodointegrante[0].pk 
    print(integrante)    
    return integrante                                                      
@register.filter
def datosgrupos(datos):
    total=0
    integrantes=nodos_gruposIntegrantes.objects.filter(fk_nodogrupo_id=datos)
    if integrantes.exists():
       total=integrantes.count()
    return total
def createBoletin(request):
    context = {}

    tab_data = Boletin_Info.objects.all()
    
    context = {'data':tab_data}

    html_template = loader.get_template( 'Comunication/Boletin/createBoletin.html' )
    return HttpResponse(html_template.render(context, request))

def HomeViews(request):
    context={}

    profilage = Boletin_Info
    form = BoletinForm()
    
    context = {'form': form}
    html_template = loader.get_template( 'Comunication/Boletin/homeBoletin.html' )
    return HttpResponse(html_template.render(context, request))


# @api_view(['POST'])   
# @authentication_classes([])
# @permission_classes([])
# @login_required(login_url="/login/")
def addboletin(request):
    if request.method == "POST":
           
        titulo_v = request.POST.get('titulo', None)
        contenido_v = request.POST.get('contenido', None)
        path_recurso_v = request.POST.get('path_recurso', None)
        fech_inicial_v = request.POST.get('fecha_in', None)
        fech_final_v = request.POST.get('fecha_out', None)
        status_v = request.POST.get('status', None)
    
        # fs = FileSystemStorage(location=settings.MEDIA_ROOT)
        Ruta = settings.MEDIA_ROOT + '/recursoBoletin'
        if os.path.isdir(Ruta):
            print("existe")
        else:
            
            os.mkdir(os.path.join(Ruta))

        cadena = path_recurso_v
    
        posicion=0

        while posicion != -1:
            posicion=cadena.find('src',posicion)
            if posicion != -1:
            
                cadena1=cadena[posicion+6:]
                pos_last=cadena1.index('"')
                cadena2=cadena1[:pos_last]

                cadena1=cadena2[24:]

                cadena3=cadena1.replace('/', "media/recursoBoletin/", 1)
                source= r'%s'%str(os.path.join('core/'+cadena2))
            
                destination=r'%s'%str(os.path.join('core/'+cadena3))
                
                shutil.move(source,destination)
                path_cadena=cadena2[:25]
                cadena_fin=cadena.replace(path_cadena, "media/recursoBoletin/")
                 

                posicion+=1
        
        nueva_cadena=chan_width(cadena_fin)

        ruta_ckeditor= settings.MEDIA_ROOT +"/"+ settings.CKEDITOR_UPLOAD_PATH
        # print(ruta_ckeditor)
        if os.path.isdir(ruta_ckeditor):
            # print("eliminar UPLOADS")
            shutil.rmtree(ruta_ckeditor)
            
                      
        # print(nueva_cadena)
          
        boletin = Boletin_Info.objects.create(titulo=titulo_v,contenido=contenido_v,fech_inicio=fech_inicial_v,fech_fin=fech_final_v,path_recurso=nueva_cadena,requiere_accion=1,url_accion='ninguno',status=status_v)
        boletin.save()

        return redirect('createBoletin')
        
       
def acciones_boletin(request):
    context = {}
    
    if request.method == "POST": 

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':

            if request.body:
                
                    data = json.load(request)
                # try:                
                    if data["acceso"] == "delete":
                        
                        row_boletin = Boletin_Info.objects.get(pk=int(data["id"]))
                        row_boletin.delete()

                        return JsonResponse({"message":"okey"})

                # except:
        
                    return JsonResponse({"message":"error"}, status=500)

def edit_boletin(request, id):
    
    context = {}
    
    row_boletin = Boletin_Info.objects.get(pk=id) if id else None
    form = BoletinForm(instance=row_boletin)
    context={'form':form, 'id':id, 'data':Boletin_Info.objects.filter(pk=id)}

    html_template = (loader.get_template('Comunication/Boletin/edit_boletin_save.html'))
    return HttpResponse(html_template.render(context, request))

def edit_boletin_save(request):
    context = {}
    if request.method == "POST":
        titulo_v = request.POST.get('titulo', None)
        contenido_v = request.POST.get('contenido', None)
        path_recurso_v = request.POST.get('path_recurso', None)
        fech_inicial_v = request.POST.get('fecha_in', None)
        fech_final_v = request.POST.get('fecha_out', None)
        status_v = request.POST.get('status', None)
        idboletin_v = request.POST.get('idboletin', None)
        
        cadena_up=path_recurso_v
        for item in Boletin_Info.objects.filter(pk=idboletin_v):
            cadena_bd=item.path_recurso

        posicion=0

        
        Ruta = settings.MEDIA_ROOT+"/"+settings.CKEDITOR_UPLOAD_PATH
        if os.path.isdir(Ruta):
            print("existe")
        else:     
            
            os.makedirs(os.path.join(Ruta+str(datetime.today().strftime('%Y/%m/%d'))))
            
        
        while posicion != -1:
            posicion=cadena_bd.find('src',posicion)
            if posicion != -1:
                
                cadena1=cadena_bd[posicion+6:]
                pos_last=cadena1.index('"')
                cadena2=cadena1[:pos_last]

                cadena3=cadena2.replace('media/recursoBoletin', "media/uploads/"+str(datetime.today().strftime('%Y/%m/%d')), 1)
                # print(cadena3)
                    
                    
                source= r'%s'%str(os.path.join('core'+cadena2))
                    
                destination=r'%s'%str(os.path.join('core'+cadena3))
                        
                shutil.move(source,destination)
                    
                    
                posicion+=1
            
            
        posicion=0
        while posicion != -1:
            posicion=cadena_up.find('src',posicion)
            if posicion != -1:
                
                cadena1=cadena_up[posicion+6:]
                pos_last=cadena1.index('"')
                cadena2=cadena1[:pos_last]

                    
                cadena3=cadena2.replace('media/recursoBoletin', "media/uploads/"+str(datetime.today().strftime('%Y/%m/%d')), 1)
                # print(cadena3)

                cadena1=cadena3[24:]

                cadena4=cadena1.replace('/', "media/recursoBoletin/", 1)
                source= r'%s'%str(os.path.join('core'+cadena3))
                
                destination=r'%s'%str(os.path.join('core'+cadena4))
                    
                shutil.move(source,destination)
                path_cadena=cadena3[:25]
                path_recurso_v=cadena_up.replace(path_cadena, "media/recursoBoletin/")
                    

                posicion+=1


        ruta_ckeditor= settings.MEDIA_ROOT+"/"+settings.CKEDITOR_UPLOAD_PATH
        
        if os.path.isdir(ruta_ckeditor):
            
            shutil.rmtree(ruta_ckeditor)
        # print(path_recurso_v)

        nueva_cadena=chan_width(path_recurso_v)

        boletin = Boletin_Info.objects.get(pk=idboletin_v)

        boletin.titulo=titulo_v
        boletin.contenido=contenido_v
        boletin.fech_inicio=fech_inicial_v
        boletin.fech_fin=fech_final_v
        boletin.path_recurso=nueva_cadena
        boletin.requiere_accion=0
        boletin.url_accion='ninguno'
        boletin.status=status_v


        boletin.save()

        return redirect('createBoletin')
                
def chan_width(cadena):
    posicion=0
    while posicion != -1:
            posicion=cadena.find('width',posicion)
            if posicion != -1:
                
                cadena1=cadena[posicion:]
                pos_last=cadena1.index('px')
                cadena2=cadena1[:pos_last]
                cadena=cadena.replace(cadena2, "width:390") 
                    
                posicion+=1

    return(cadena)
        

              

def showBoletin(request):
    context = {'data': Boletin_Info.objects.all()}

    if request.method == "POST": 

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':

            if request.body:

                html_template = loader.get_template( 'Comunication/Boletin/showBoletin.html' )
                return HttpResponse(html_template.render(context, request))

# endblock boletin-info

def emailTest(request):
    context = {"titulo": "Account Registration Link", "user": "publico.nombre" + " " + "publico.apellido",
                                "content": "Thank you for joining the " + 
                                    "settings.EMPRESA_NOMBRE" + " team, follow the link below to register  your account:",
                                "enlace": "enlace", "enlaceTexto": "click here!", "empresa": "settings.EMPRESA_NOMBRE",
                                "urlimage": "settings.EMPRESA_URL_LOGO"}
    send_mail(create_mail("tadifred@gmail.com", "Account Registration Link", "base_email_template_pro.html",
                                        context))
    return HttpResponse("fine")
def Registro_enviopost(request):
    
    context = {}
    html_template = loader.get_template( 'registroPost.html' )
    return HttpResponse(html_template.render(context, request))
def modalAddenvios(request):
    if request.method == "POST":
       if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        
        try:
            if request.body:    
                data = json.load(request)
                
                print(data)
                if data['method'] == "Show":
                    escuela=Estructuraprograma.objects.filter(valor_elemento='Process')
                    context = {'escuela':escuela}
                    html_template = (loader.get_template('ModalAddenvio.html'))
                    return HttpResponse(html_template.render(context, request))
                elif data['method'] == "Editar":
                     edita=Entrenamiento_Post.objects.get(pk=data['pk'])
                     escuela=Estructuraprograma.objects.filter(valor_elemento='Process')
                     context = {'edita':edita,'escuela':escuela}
                     html_template = (loader.get_template('ModalAddenvio.html'))
                     return HttpResponse(html_template.render(context, request))
                elif data['method'] == "Create":
                     print(data)
                     save_post=Entrenamiento_Post.objects.create()
                     save_post.link_post=data['data']['descriptionActivity']
                     save_post.fk_escuela_id=data['data']['Escuela']
                     save_post.fk_modulo_id=data['data']['Modulo']
                     save_post.fk_topico_id=data['data']['estatusLesson']
                     save_post.orden=len(Entrenamiento_Post.objects.all()) + 1
                     save_post.save()
                     return JsonResponse({"message":"ok"})
                elif data['method'] == 'Update':
                     print(data)  
                     edita_post=Entrenamiento_Post.objects.get(pk=data['id'])
                     edita_post.link_post=data['data']['descriptionActivity']
                     edita_post.fk_escuela_id=data['data']['Escuela']
                     edita_post.fk_modulo_id=data['data']['Modulo']
                     edita_post.fk_topico_id==data['data']['estatusLesson']                    
                     edita_post.save()
                     return JsonResponse({"message":"ok"}) 
                elif data["method"] == "sort":
                     print(data)
                     paginas=Entrenamiento_Post.objects.all()
                     i = 1
                     for d in data['data']:
                         if d != None:
                            pagina = paginas.get(id_post=d)
                            pagina.orden = i
                            i = i + 1
                            pagina.save()
                     return JsonResponse({"message":"ok"}, status=200)
                elif data['method'] == 'Delete':
                     print(data)  
                     delete_post=Entrenamiento_Post.objects.get(pk=data['id'])
                     delete_post.delete()
                     return JsonResponse({"message":"ok"})  
        except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)
def RenderPost(request):
    if request.method == "POST":
       if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        
        try:
            if request.body:    
                data = json.load(request)
                lista=[]
                if data["query"] == "":
                   grupos=Entrenamiento_Post.objects.all().order_by('orden')
                   
                   paginator = Paginator(grupos, data["limit"])
                   lista = paginator.get_page(data["page"])
                   page = data["page"]
                   limit = data["limit"]      
                  
                   context = {"grupos":grupos,"page": page,"limit": limit,'data':lista}
                   html_template = (loader.get_template('renderPost.html'))
                   return HttpResponse(html_template.render(context, request)) 
                           
        except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)        
def programar_post(request):
    if request.method == "POST":
       if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        
        try:
            if request.body:    
                data = json.load(request)
                print(data)
                lista=[]
                if data["query"] == "":
                   programar='' 
                   programado=Entrenamiento_Post_Envio.objects.all() 
                   if programado.exists():
                      programar=programado[0] 
                   frecuencia=ConfTablasConfiguracion.obtenerHijos('Ritmo_Capacitacion')
                   context = {'frecuencia':frecuencia,'programado':programar}
                   print(context)
                   html_template = (loader.get_template('Post_envio.html'))
                   return HttpResponse(html_template.render(context, request)) 
                elif data['query'] == "Save":
                    
                   programado=Entrenamiento_Post_Envio.objects.all() 
                   if programado.exists():
                    programado.delete()
                    programar=[]
                    datosjson=""
                    obj={}
                    datos = {}
                    if data['tipo']=='publico':                   
                       obj["Nodos"]="" 
                       obj["Publico"]=data['receptores']            
                    
                       programar.append(obj or 0)
                       datos['receptores']=programar
                       print(data)                  
                    elif data['tipo'] =='nodos':  
                       obj["Nodos"]=data['receptores'] 
                       obj["Publico"]=""            
                    
                       programar.append(obj or 0)
                       datos['receptores']=programar
                       print(data)
                    
                    todos=Entrenamiento_Post.objects.all()
                    for item in todos:
                        post=Entrenamiento_Post_Envio.objects.create()
                        post.fk_post_id=item.id_post
                        post.tipo_recordatorio_id=data['tiempo']
                        post.tiempo_recordatorio=data['reps']
                        post.tipo_receptor=json.dumps(datos)
                        post.save()
                    return JsonResponse({"message":"ok"})
                   else:
                    programar=[]
                    datosjson=""
                    obj={}
                    datos = {}
                    if data['tipo']=='publico':                   
                       obj["Nodos"]="" 
                       obj["Publico"]=data['receptores']            
                    
                       programar.append(obj or 0)
                       datos['receptores']=programar
                       print(data)                  
                    elif data['tipo'] =='nodos':  
                       obj["Nodos"]=data['receptores'] 
                       obj["Publico"]=""            
                    
                       programar.append(obj or 0)
                       datos['receptores']=programar
                       print(data)
                    
                    todos=Entrenamiento_Post.objects.all()
                    for item in todos:
                        post=Entrenamiento_Post_Envio.objects.create()
                        post.fk_post_id=item.id_post
                        post.tipo_recordatorio_id=data['tiempo']
                        post.tiempo_recordatorio=data['reps']
                        post.tipo_receptor=json.dumps(datos)
                        post.save()
                    return JsonResponse({"message":"ok"})             
        except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)
def renderTipocombo(request):
    if request.method == "POST":
       if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        
        try:
            if request.body:    
                data = json.load(request)
                print(data)
                lista=[]
                if data["tipo"] == "Publico":
                   publico=AppPublico.objects.all()
                   paginator = Paginator(publico, data["limit"])
                   lista = paginator.get_page(data["page"])
                   page = data["page"]
                   limit = data["limit"]
                   context = {"page": page,"limit": limit,'publico':publico,'data':lista}
                   html_template = (loader.get_template('Tiporeceptor.html'))
                   return HttpResponse(html_template.render(context, request)) 
                elif data["tipo"]== "Nodos" :
                   grupos=nodos_grupos.objects.filter(fk_grupoNodo_padre_id=None,status_grupo=60)
                   print(grupos)
                   context = {'grupo':grupos}
                   html_template = (loader.get_template('rendercomboreceptor.html'))
                   return HttpResponse(html_template.render(context, request))           
                elif data['query'] == "Hijos":
                    print(data)
                    grupos=nodos_grupos.objects.filter(fk_grupoNodo_padre_id=data['pk'])
                    print("yes")
                    if grupos.exists():
                        
                       context = {'grupo':grupos}
                    else:
                       hijo=nodos_grupos.objects.filter(if_gruponodo=data['pk'])
                       context = {'grupo':hijo,'elegido':hijo[0],'fin':"fin"}
                       print(context)
                    html_template = (loader.get_template('rendercomboreceptor.html'))
                    return HttpResponse(html_template.render(context, request))
               
        except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)                   
def notifications(request):
    context={}
    temaN=""
    listas=[]
    user = request.user
    rol=user.fk_rol_usuario
    print(rol)
    if str(rol) == "Estudiante" or str(rol)=="Interesado" :
       userpu= AppPublico.objects.filter(user_id=user)
       print(userpu)
       if userpu.exists():
           nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=userpu[0])  
           print(nodosuser)
           data=notificaciones.objects.all()
           if data.exists():
              for item in data: 
                  sivio=Notificaciones_vistos_personas.objects.filter(fk_notificacion_id=item.id_public_notificaciones)
                  if not sivio.exists():
                     print("voy") 
                     if item.tipo_mensaje =="1": 
                        especifico=json.loads(item.destinatario) 
                        notifi_user=especifico['datos_resumen'][0]['especifico'] 
                        if notifi_user == str(nodosuser.pk):
                           temaN=item
                           print(temaN)
                           listas.append(temaN)
                     elif item.tipo_mensaje  =="2":
                          especifico=json.loads(item.destinatario) 
                          notifi_user=especifico['datos_resumen'][0]['general'] 
                          if notifi_user== "todos":
                             temaN=item
                             print(temaN)
                             listas.append(temaN) 
                     elif item.tipo_mensaje =="3" :
                          especifico=json.loads(item.destinatario) 
                          notifi_user=especifico['datos_resumen'][0]['nodo']
                          verificar=nodos_gruposIntegrantes.objects.filter(fk_public=userpu[0],fk_nodogrupo_id=notifi_user) 
                          if verificar.exists()  :
                             temaN=item
                             print(temaN)
                             listas.append(temaN)            
                  else:
                        print("no voyaaaaaa") 
                        if item.tipo_mensaje =="1":  
                           vistox=json.loads(sivio[0].vistox)
                           print(vistox)
                           confirmacion=vistox['datos_vistos'][0]['visto_por']
                           especifico=json.loads(item.destinatario) 
                           notifi_user=especifico['datos_resumen'][0]['especifico'] 
                           if notifi_user == str(nodosuser.pk) :
                              temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                              listas.append(temaN) 
                             
                        elif item.tipo_mensaje  =="2":
                            vistox=json.loads(sivio[0].vistox)
                            confirmacion=vistox['datos_vistos'][0]['visto_por'] 
                            if not confirmacion == str(nodosuser.pk) :
                               temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                               listas.append(temaN) 
                            else:
                              temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                              listas.append(temaN)   
                        elif item.tipo_mensaje =="3" :
                            especifico=json.loads(item.destinatario) 
                            notifi_user=especifico['datos_resumen'][0]['nodo']
                            verificar=nodos_gruposIntegrantes.objects.filter(fk_public=userpu[0],fk_nodogrupo_id=notifi_user) 
                            if verificar.exists()  :
                               vistox=json.loads(sivio[0].vistox)
                               confirmacion=vistox['datos_vistos'][0]['visto_por'] 
                               if not confirmacion == str(nodosuser.pk) :
                                   temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                   listas.append(temaN)                      
                               else:
                                    temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                    listas.append(temaN)
               
               
    context={"data":listas}
    html_template=loader.get_template('notifications.html')

    return HttpResponse(html_template.render(context, request))
def notificacionesindex(request):
    user = request.user
   
    listas=[]
    temaN=""
    if request.method == "POST":
        if request.headers.get('x-requested-with') == 'XMLHttpRequest': 
          try:     
            if request.body:
                d_body=json.load(request)
                #print(d_body)
                rol=user.fk_rol_usuario
                if str(rol) == "Estudiante" or str(rol)=="Interesado" :
                   userpu= AppPublico.objects.filter(user_id=user)
                   #print(userpu)
                   if userpu.exists():
                      nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=userpu[0])  
                      #print(nodosuser)
                      data=notificaciones.objects.all()
                      if data.exists():
                         for item in data: 
                             sivio=Notificaciones_vistos_personas.objects.filter(fk_notificacion_id=item.id_public_notificaciones)
                             if not sivio.exists():
                                #print('siv') 
                                if item.tipo_mensaje =="1": 
                                   especifico=json.loads(item.destinatario) 
                                   notifi_user=especifico['datos_resumen'][0]['especifico'] 
                                   #print(notifi_user)
                                   if notifi_user == str(nodosuser.pk):
                                      temaN=item
                                      #print('hambreeeeee')
                                      listas.append(temaN)
                                elif item.tipo_mensaje  =="2":
                                     especifico=json.loads(item.destinatario) 
                                     notifi_user=especifico['datos_resumen'][0]['general'] 
                                     if notifi_user== "todos":
                                        temaN=item
                                        #print(temaN)
                                        listas.append(temaN) 
                                elif item.tipo_mensaje =="3" :
                                     especifico=json.loads(item.destinatario) 
                                     notifi_user=especifico['datos_resumen'][0]['nodo']
                                     verificar=nodos_gruposIntegrantes.objects.filter(fk_public=userpu[0],fk_nodogrupo_id=notifi_user) 
                                     if verificar.exists()  :
                                        temaN=item
                                        print(temaN)
                                        listas.append(temaN)            
                             else:
                                #print("no voy") 
                                if item.tipo_mensaje =="1":  
                                   vistox=json.loads(sivio[0].vistox)
                                   confirmacion=vistox['datos_vistos'][0]['visto_por'] 
                                   especifico=json.loads(item.destinatario) 
                                   notifi_user=especifico['datos_resumen'][0]['especifico']
                                   if not confirmacion == str(nodosuser.pk) :
                                      #print("es")
                                      if notifi_user == str(nodosuser.pk) :
                                         #print("pero bueno") 
                                         temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                         listas.append(temaN) 
                                elif item.tipo_mensaje  =="2":
                                     #print("no te olvides de la señal esta semana Dios")
                                     especifico=json.loads(item.destinatario) 
                                     notifi_user=especifico['datos_resumen'][0]['general']
                                     vistox=json.loads(sivio[0].vistox)
                                     #print(vistox)
                                     confirmacion=vistox['datos_vistos']
                                     #print(confirmacion[0])
                                     x=0
                                     marca=None
                                     for confirma in confirmacion:
                                         #int(confirma['visto_por'])
                                         
                                         if nodosuser.pk !=  int(confirma['visto_por']):
                                               marca=True
                                               
                                         else:
                                               marca=False
                                               break
                                     #print(marca)          
                                     if marca: 
                                        temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)          
                                        listas.append(temaN)                     
                                      
                                elif item.tipo_mensaje =="3" :
                                     #print("no te olvides de la señal esta semana Dios")
                                     especifico=json.loads(item.destinatario) 
                                     notifi_user=especifico['datos_resumen'][0]['nodo']
                                    
                                       
                                     vistox=json.loads(sivio[0].vistox)
                                     #print(vistox)
                                     confirmacion=vistox['datos_vistos']
                                     #print(confirmacion[0])
                                     x=0
                                     marca=None
                                     for confirma in confirmacion:
                                         #int(confirma['visto_por'])
                                         verificar=nodos_gruposIntegrantes.objects.filter(pk=int(confirma['visto_por']),fk_nodogrupo_id=notifi_user  ) 
                                         if verificar.exists():
                                            #print(verificar[0].pk)
                                            if nodosuser.pk !=  verificar[0].pk:
                                               marca=True
                                               
                                            else:
                                               marca=False
                                               break
                                     #print(marca)          
                                     if marca: 
                                        temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)          
                                        listas.append(temaN)                     
                elif str(rol) == "Admin":
                     print("entro")
                     data=notificaciones.objects.filter(fk_public_remitente_id=1)
                     #print(data)
                     if data.exists():                        
                        for item in data: 
                            if item.tipo_mensaje  =="2":
                               especifico=json.loads(item.destinatario) 
                               notifi_user=especifico['datos_resumen'][0]['general']
                               #print(notifi_user)
                               if notifi_user == 'todos':
                                  temaN=data
                                  listas.append(temaN)
                                                                    
                
              
                if d_body["contenido"] == "<span>":
                    pass 
                    lista=[]
                    i=0
                    for datos in (listas):
                        print('span')
                        #print(datos)
                        pass
                        i+=1
                        lista.append(datos)  
                    

                    return JsonResponse({"numer": i })       
                    

                if d_body["contenido"] == "<li>":        
                    print("Cristo Aqui")
                    context = {'datos':listas}
                    html_template = loader.get_template('li_notificaciones.html')
                    return HttpResponse(html_template.render(context, request))
          except Exception as e:
                print(e)
                return JsonResponse({"message":"error"}, status=500)       
def contentnotify(request):
    context={}
    
    idUser=request.user
    userpu= AppPublico.objects.filter(user_id=idUser)
    print(userpu)
    user=AppPublico.objects.filter(user_id__fk_rol_usuario_id=110)
    print("es")
    print(user)
    if request.method== 'POST':
        pass
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            pass
            if request.body:
                data=json.load(request)

                if data["method"] == "delete":
                    print(data["idCheckbox"])
                    for item in data["idCheckbox"]:

                        notify=notificaciones.objects.get(pk=data["idCheckbox"][item])
                        palelera = Papelera_notificaciones()
                        notify_visto=Notificaciones_vistos_personas.objects.get(fk_notificacion_id=data["idCheckbox"][item])
                        palelera.fecha_notificacion=notify.fecha_notificacion
                        palelera.descripcion_texto=notify.descripcion_texto
                        palelera.titulo_notificacion=notify.titulo_notificacion
                        palelera.tipo_mensaje=notify.tipo_mensaje
                        palelera.fk_modalid_notificacion=notify.fk_modalidad_notificacion
                        palelera.fk_public_destinatario_id=userpu[0].pk
                        palelera.fk_public_remitente_id=user[0].pk
                        palelera.save()
                        if notify.marca_eliminar ==1:
                           notify.delete()
                           notify_visto.delete()
                    return JsonResponse({"message":"Deleted"})

                if data["render"] == "true":
                   temaN=""
                   listas=[]
                   user = request.user
                   rol=user.fk_rol_usuario
                   if str(rol) == "Estudiante" or str(rol)=="Interesado" :
                      userpu= AppPublico.objects.filter(user_id=user)
                      print(userpu)
                      if userpu.exists():
                         nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=userpu[0])  
                         print(nodosuser)
                         data=notificaciones.objects.all()
                         if data.exists():
                            for item in data: 
                                sivio=Notificaciones_vistos_personas.objects.filter(fk_notificacion_id=item.id_public_notificaciones)
                                if not sivio.exists():
                                   print("voy") 
                                   if item.tipo_mensaje =="1": 
                                      especifico=json.loads(item.destinatario) 
                                      notifi_user=especifico['datos_resumen'][0]['especifico'] 
                                      if notifi_user == str(nodosuser.pk):
                                         temaN=item
                                         print(temaN)
                                         listas.append(temaN)
                                   elif item.tipo_mensaje  =="2":
                                       especifico=json.loads(item.destinatario) 
                                       notifi_user=especifico['datos_resumen'][0]['general'] 
                                       if notifi_user== "todos":
                                          temaN=item
                                          print(temaN)
                                          listas.append(temaN) 
                                   elif item.tipo_mensaje =="3" :
                                       especifico=json.loads(item.destinatario) 
                                       notifi_user=especifico['datos_resumen'][0]['nodo']
                                       verificar=nodos_gruposIntegrantes.objects.filter(fk_public=userpu[0],fk_nodogrupo_id=notifi_user) 
                                       if verificar.exists()  :
                                          temaN=item
                                          print(temaN)
                                          listas.append(temaN)            
                         else:
                            print("no voy") 
                            if item.tipo_mensaje =="1":  
                               vistox=json.loads(sivio[0].vistox)
                               confirmacion=vistox['datos_vistos'][0]['visto_por'] 
                               if not confirmacion == str(nodosuser.pk) :
                                  temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                  listas.append(temaN) 
                               else: 
                                  temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                  listas.append(temaN)  
                            elif item.tipo_mensaje  =="2":
                               vistox=json.loads(sivio[0].vistox)
                               confirmacion=vistox['datos_vistos'][0]['visto_por'] 
                               if not confirmacion == str(nodosuser.pk) :
                                  temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                  listas.append(temaN) 
                               else:
                                  temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                  listas.append(temaN)   
                            elif item.tipo_mensaje =="3" :
                                especifico=json.loads(item.destinatario) 
                                notifi_user=especifico['datos_resumen'][0]['nodo']
                                verificar=nodos_gruposIntegrantes.objects.filter(fk_public=userpu[0],fk_nodogrupo_id=notifi_user) 
                                if verificar.exists()  :
                                   vistox=json.loads(sivio[0].vistox)
                                   confirmacion=vistox['datos_vistos'][0]['visto_por'] 
                                   if not confirmacion == str(nodosuser.pk) :
                                      temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                      listas.append(temaN)                      
                                   else:
                                      temaN=notificaciones.objects.get(pk = item.id_public_notificaciones)
                                      listas.append(temaN)
                   elif str(rol) == "Admin":
                     data=notificaciones.objects.filter(fk_public_remitente__user_id_fk_rol_usuario=ConfTablasConfiguracion.objects.filter(valor_elemento="Admin"))
                     print(data)
                     #if data.exists():
    
                    
                context={"data":listas}
                html_template=loader.get_template('contenidoNotify.html')
                return HttpResponse(html_template.render(context, request))
def visto_notificacion(request):
    context={}
    idUser=request.user
    # data_notify = Public_notificaciones.objects.filter(fk_public_destinatario=int(idUser))
    
    if request.method== 'POST':
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
         try:  
            if request.body:
                data=json.load(request)
                print(data)
                if data["method"] == "visto": 
                   userpu= AppPublico.objects.filter(user_id=idUser)
                   nodosuser=nodos_gruposIntegrantes.objects.get(fk_public=userpu[0])   
                   data_notify = notificaciones.objects.filter(pk=data['pk']) 
                   if data_notify.exists():
                      visto_notify=Notificaciones_vistos_personas.objects.filter(fk_notificacion_id=data_notify[0].pk)
                      if not visto_notify.exists():
                        print('hola')  
                        save_visto= Notificaciones_vistos_personas.objects.create() 
                        save_visto.fk_notificacion_id=data_notify[0].pk
                        save_visto.marca_visto=1
                        visto=[]
                        objvisto={}
                        vistos = {}
                        objvisto["visto_por"]= str(nodosuser.pk)          
                        visto.append(objvisto or 0)
                        vistos['datos_vistos']=visto  
                        vision=json.dumps(vistos)    
                        save_visto.vistox=vision 
                        save_visto.save()
                      else:    
                        visto_notify=Notificaciones_vistos_personas.objects.filter(fk_notificacion_id=data_notify[0].pk)
                        nuevo_visto=json.loads(visto_notify[0].vistox)
                        print(nuevo_visto["datos_vistos"])
                        ver=None
                        for confirma in nuevo_visto["datos_vistos"]:
                        #     #int(confirma['visto_por'])
                            if int(confirma["visto_por"]) == nodosuser.pk:
                               ver=True
                               break
                            else:
                               ver=False 
                        print(ver)       
                        if ver== False:       
                           y = { "visto_por" :  str(nodosuser.pk)}
                           
                           nuevo_visto["datos_vistos"].append(y)
                           mailss=json.dumps(nuevo_visto)
                           visto_vez=Notificaciones_vistos_personas.objects.get(fk_notificacion_id=data_notify[0].pk)
                           visto_vez.vistox=mailss
                           visto_vez.save()
                           
                   return JsonResponse({"message":"ok"})              
         except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)       
def createnotify(request):
    context={}
    
    idUser=request.user
    rol=idUser.fk_rol_usuario
    print("yess")
    print(rol)
    combomodalidad=ConfTablasConfiguracion.obtenerHijos('Notific')
    if str(rol) == 'Admin' or str(rol) == 'Lider' or str(rol) == "Estudiante" or str(rol)=="Interesado" :
          
          context={'data2':combomodalidad, "rol":rol }
    
    
    html_template=loader.get_template('crearNotific.html')

    return HttpResponse(html_template.render(context, request))           
def destinatarios(request):
    if request.method == 'POST':
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
          try:  
            if request.body:
                data=json.load(request)
                print(data)
                valor=data["id"]
                if data["type"] == "rol":
                   datas=AppPublico.objects.filter(user_id__fk_rol_usuario__valor_elemento=valor)
                   context={"data":datas,"tipo":data["type"]}
                   html_template=loader.get_template('renderizadoNot.html')
                   return HttpResponse(html_template.render(context, request))
                elif data["type"] == "grupo":
                  if not data["id"] =="Regresar":  
                   datas=nodos_grupos.objects.filter(pk=valor)
                   context={"data":datas,"tipo":data["type"]}
                   html_template=loader.get_template('renderizadoNotdos.html')
                   return HttpResponse(html_template.render(context, request)) 
                  else:
                   datas=False
                   context={"data":datas,"tipo":data["type"]}
                   html_template=loader.get_template('renderizadoNotdos.html')
                   return HttpResponse(html_template.render(context, request)) 
                elif data["type"] == "busqueda":
                   datas=AppPublico.objects.filter(
                    Q(nombre=data["id"]) |
                    Q(apellido=data["id"])
                    )
                   context={"data":datas,"tipo":data["type"]}
                   html_template=loader.get_template('Rendernames.html')
                   return HttpResponse(html_template.render(context, request)) 
          except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)
def mostrarmensaje(request):
    idUser=request.user
    rol=idUser.fk_rol_usuario
    remitente=None
    #rol = user.CtaUsuario.fk_rol_usuario.valor_elemento
    if request.method == 'POST':
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            if request.body:
                data=json.load(request)
                if data["metodo"] == "guardar":
                    try:
                        print(data)
                       
                        Pub_notify=notificaciones()
                        Pub_notify.titulo_notificacion=data["data"]["txtSearch2"]
                        Pub_notify.descripcion_texto=data["data"]["message"]
                        Pub_notify.url_anexo=data["data"]["txtSearch3"]                        
                        Pub_notify.tipo_mensaje=data["data"]["Tipo_Notificacion"]
                        Pub_notify.flag_mensaje=data["data"]["Flag_mensaje"]
                        Pub_notify.fecha_notificacion=datetime.now()
                       
                        if  data["data"]["Tipo_Notificacion"] == "1":
                            integrante=nodos_gruposIntegrantes.objects.get(fk_public_id=int(data["data"]["category_public"] ))
                            print("entro")
                            visto=[]
                            objvisto={}
                            vistos = {}
                            objvisto["especifico"]= str(integrante.pk)         
                            visto.append(objvisto or 0)
                            vistos['datos_resumen']=visto  
                            vision=json.dumps(vistos) 
                            Pub_notify.destinatario=vision
                        elif  data["data"]["Tipo_Notificacion"] == "2":
                            if rol== "Estudiante"  or rol=="Interesado": 
                               visto=[]
                               objvisto={}
                               vistos = {}
                               objvisto["general"]= "todos" 
                               objvisto["peticion"]= "Admin"         
                               visto.append(objvisto or 0)
                               vistos['datos_resumen']=visto  
                               vision=json.dumps(vistos) 
                               Pub_notify.destinatario=vision
                        elif  data["data"]["Tipo_Notificacion"] == "3":   
                            visto=[]
                            objvisto={}
                            vistos = {}
                            objvisto["nodo"]=data["data"]["categoryProgram"]           
                            visto.append(objvisto or 0)
                            vistos['datos_resumen']=visto  
                            vision=json.dumps(vistos) 
                            Pub_notify.destinatario=vision
                        if  rol == "Admin" or rol== "Estudiante"  or rol=="Interesado":
                            remitente=1
                        Pub_notify.fk_public_remitente_id=remitente
                        if 'checkDurationC' in data["data"]:
                            print("aqui es")
                            Pub_notify.marca_eliminar="1"
                        else:
                            Pub_notify.marca_eliminar="0"    
                               
                        Pub_notify.fk_modalidad_notificacion_id=int(data["data"]["Modalidad_Notificacion"])
                        if 'checkDurationD' in data["data"]:
                            print("aqui es")
                            Pub_notify.request_response=1
                        else:
                            Pub_notify.request_response=0 
                        Pub_notify.save()
                        return JsonResponse({"message":"ok"})
                            
                      
                    except Exception as e:
                          print(e)
                          return JsonResponse({"message":"error"}, status=500)

               
def RenderNotificaciones(request):
    if request.method == "POST":
       if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        
        try:
            if request.body:    
                data = json.load(request)
                lista=[]
                if data["query"] == "":
                      
                  
                   idUser=request.user
                   rol=idUser.fk_rol_usuario
                   print("yess")
                   print(rol)
                   combomodalidad=ConfTablasConfiguracion.obtenerHijos('Notific')
                   if str(rol) == 'Admin':
                      print("voy aqui")
                      combadmin = ConfTablasConfiguracion.obtenerHijos('Roles')
                      data= AppPublico.objects.filter(Q(user_id__fk_rol_usuario__valor_elemento="Interesado") |
                                                      Q(user_id__fk_rol_usuario__valor_elemento="Estudiante"))
                      context={"data":combadmin, "combo":'comboAdmin1', "data1":data, 'data2':combomodalidad, "rol":rol }
                      html_template = (loader.get_template('renderNottwo.html'))
                      return HttpResponse(html_template.render(context, request)) 
                   elif str(rol) == "Estudiante" or str(rol)=="Interesado" :
                      print("voy aqui")
                      combadmin = ConfTablasConfiguracion.obtenerHijos('Roles')
                      data= AppPublico.objects.filter(Q(user_id__fk_rol_usuario__valor_elemento="Interesado") |
                                                      Q(user_id__fk_rol_usuario__valor_elemento="Estudiante"))
                      context={"data":combadmin, "combo":'comboAdmin1', "data1":data, 'data2':combomodalidad, "rol":rol }
                      html_template = (loader.get_template('renderNottwo.html'))
                      return HttpResponse(html_template.render(context, request)) 
                             
        except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)        
def RenderComborecurso(request):
    if request.method == "POST":
        if request.headers.get('x-requested-with') == 'XMLHttpRequest': 
         try:
            if request.body:
                user = request.user
                rol=user.fk_rol_usuario 
                print(rol) 
                context={}
                title=False
                data = json.load(request)
                grupos=""
                if data["method"] == "Show":
                    if str(rol) == 'Lider':
                       print('hola') 
                       publico=AppPublico.objects.get(user_id=user) 
                       print(user)
                       grupos=nodos_grupos.objects.filter(fk_liderGrupo=publico,status_grupo=60) 
                       print(grupos)
                       context = {'grupo':grupos}
                       html_template = (loader.get_template('lidernodo.html'))
                       return HttpResponse(html_template.render(context, request)) 
                    else:
                      print(data)
                      grupos=nodos_grupos.objects.filter(fk_grupoNodo_padre_id=None,status_grupo=60)
                      print(grupos)
                      context = {'grupo':grupos}
                      html_template = (loader.get_template('combonodo.html'))
                      return HttpResponse(html_template.render(context, request)) 
                elif data['method'] == "Hijos":
                    print(data)
                    if not data["pk"]== "Regresar":
                       grupos=nodos_grupos.objects.filter(fk_grupoNodo_padre_id=data['pk'])
                       print(grupos)
                       fin=False
                       if grupos.exists():
                          print("si") 
                          context = {'grupo':grupos}
                       else:
                          fin=True 
                          print("no") 
                          hijo=nodos_grupos.objects.filter(if_gruponodo=data['pk'])
                          print(hijo)
                          context = {'grupo':hijo,'elegido':hijo[0],"fin":fin}
                          print(context)
                    else:
                      grupos=nodos_grupos.objects.filter(fk_grupoNodo_padre_id=None,status_grupo=60)
                      print(grupos)
                      context = {'grupo':grupos} 
                    html_template = (loader.get_template('combonodo.html'))
                    return HttpResponse(html_template.render(context, request))
                elif data["method"]=="Showrol":
                    combadmin = ConfTablasConfiguracion.obtenerHijos('Roles')
                    context = {"combadmin":combadmin} 
                    html_template = (loader.get_template('combolidernoT.html'))
                    return HttpResponse(html_template.render(context, request))
                elif data["method"]=="Showpublic":
                    print(data)
                    combadmin = AppPublico.objects.filter(user_id__fk_rol_usuario__valor_elemento=str(data["id"]))
                    print(combadmin)
                    context = {"combadmin":combadmin} 
                    html_template = (loader.get_template('combopublic.html'))
                    return HttpResponse(html_template.render(context, request))
         except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)
def shownotify(request):
    notify=notificaciones.objects.all()                       
    paginator = Paginator(notify, 10)    
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {'matriculasList': page_obj}
    html_template = (loader.get_template('shownotify.html'))
    return HttpResponse(html_template.render(context, request))           
def ModaleditNotifi(request):
    idUser=request.user
    if request.method == "POST":
        if request.headers.get('x-requested-with') == 'XMLHttpRequest': 
         try:
            if request.body:
                context={}
                title=False
                data = json.load(request)
                print(data)
                if data["method"] == "Show":
                    notificacion=notificaciones.objects.get(pk=data['ids'])
                    print(notificacion.destinatario)
                    combomodalidad=ConfTablasConfiguracion.obtenerHijos('Notific')
                    combadmin = AppPublico.objects.all()
                    print(combadmin)
                    context = {"combadmin":combadmin,"combomodalidad":combomodalidad,"notificaciones":notificacion}
                    html_template = (loader.get_template('modaleditnotifi.html'))
                    return HttpResponse(html_template.render(context, request)) 
                elif data["method"] == "1":
                    print('entro')
                    notificacion=notificaciones.objects.get(pk=data['id'])
                    combadmin = AppPublico.objects.all()
                    print(combadmin)
                    context = {"combadmin":combadmin,"notificaciones":notificacion}
                    html_template = (loader.get_template('renderizartipomensaje.html'))
                    return HttpResponse(html_template.render(context, request))
                elif data["method"] == "2":
                    print('entro')
                    notificacion=notificaciones.objects.get(pk=data['id'])
                    combadmin = AppPublico.objects.all()
                    print(combadmin)
                    context = {"combadmin":combadmin,"notificaciones":notificacion}
                    html_template = (loader.get_template('tipogeneral.html'))
                    return HttpResponse(html_template.render(context, request))
                elif data["method"] == "3":
                    print('entro')
                    notificacion=notificaciones.objects.get(pk=data['id'])
                    combadmin = AppPublico.objects.all()
                    print(combadmin)
                    context = {"combadmin":combadmin,"notificaciones":notificacion}
                    html_template = (loader.get_template('tiponodo.html'))
                    return HttpResponse(html_template.render(context, request))
                elif data["method"] == "Update":
                    print(data)
                    notificacion=notificaciones.objects.get(pk=data['id'])
                    notificacion.descripcion_texto=data['data']['message']
                    notificacion.titulo_notificacion=data['data']['txtSearch2']
                    notificacion.url_anexo=data['data']['txtSearch3']
                    notificacion.tipo_mensaje=data["data"]["Tipo_Notificacion"]
                    notificacion.flag_mensaje=data["data"]["Flag_mensaje"]
                    notificacion.fecha_notificacion=datetime.now()
                    #integrante=nodos_gruposIntegrantes.objects.get(fk_public_id=int(data["data"]["category_public"] ))
                    if  data["data"]["Tipo_Notificacion"] == "1":
                            integrante=nodos_gruposIntegrantes.objects.get(fk_public_id=int(data["data"]["category_public"] ))
                            print("entro")
                            visto=[]
                            objvisto={}
                            vistos = {}
                            objvisto["especifico"]= str(integrante.pk )         
                            visto.append(objvisto or 0)
                            vistos['datos_resumen']=visto  
                            vision=json.dumps(vistos) 
                            notificacion.destinatario=vision
                    elif  data["data"]["Tipo_Notificacion"] == "2":
                            visto=[]
                            objvisto={}
                            vistos = {}
                            objvisto["general"]= "todos"          
                            visto.append(objvisto or 0)
                            vistos['datos_resumen']=visto  
                            vision=json.dumps(vistos) 
                            notificacion.destinatario=vision
                    elif  data["data"]["Tipo_Notificacion"] == "3":   
                            visto=[]
                            objvisto={}
                            vistos = {}
                            objvisto["nodo"]=data["data"]["categoryProgram"]           
                            visto.append(objvisto or 0)
                            vistos['datos_resumen']=visto  
                            vision=json.dumps(vistos) 
                            notificacion.destinatario=vision
                    notificacion.fk_public_remitente_id=int(idUser.pk)
                    if 'checkDurationC' in data["data"]:
                        print("aqui es")
                        notificacion.marca_eliminar="1"
                    else:
                        notificacion.marca_eliminar="0"    
                               
                    notificacion.fk_modalidad_notificacion_id=int(data["data"]["Modalidad_Notificacion"])
                    if 'checkDurationD' in data["data"]:
                        print("aqui es")
                        notificacion.request_response=1
                    else:
                        notificacion.request_response=0 
                        

                    notificacion.save()
                    return JsonResponse({"message":"ok"}) 
                elif data["method"] == "Delete":
                     notificacion=notificaciones.objects.get(pk=data['id'])
                     palelera = Papelera_notificaciones()
                     palelera.fecha_notificacion=notificacion.fecha_notificacion
                     palelera.descripcion_texto=notificacion.descripcion_texto
                     palelera.titulo_notificacion=notificacion.titulo_notificacion
                     palelera.tipo_mensaje=notificacion.tipo_mensaje
                     palelera.fk_modalid_notificacion=notificacion.fk_modalidad_notificacion
                     palelera.fk_public_destinatario_id=int(idUser.pk)
                     palelera.fk_public_remitente_id=int(idUser.pk)
                     palelera.save()
                     notificacion.delete()
                     return JsonResponse({"message":"delete"}) 
         except Exception as e:
               print(e)
               return JsonResponse({"message":"error"}, status=500)   
def Gestion_Reportes(request):
   
    context = {}
    html_template = (loader.get_template('GestionReportes.html'))
    return HttpResponse(html_template.render(context, request)) 
def modaltopicoreport(request): 
    context = {}

    if request.method == "POST":

        if request.body:

            body = json.load(request)
            id = int(body.get('id'))

            try:

                ficha = ConfTablasConfiguracion.obtenerHijos('Reportes_topicos')  #fichas.objects.get(id_ficha=id)
                context['data'] = ficha

            except:
                
                pass

    html_template = loader.get_template( 'modaltemareporte.html' )
    return HttpResponse(html_template.render(context, request))  
def validarNombrereporte(request): 

    if request.method == "POST":

        if request.body:

            body = json.load(request)
            nombre = body.get('nombre')
            id = int(body.get('id'))
            ficha = ConfTablasConfiguracion.objects.filter(desc_elemento=nombre).exclude(id_tabla=id)   #fichas.objects.filter(nombre_ficha=nombre).exclude(id_ficha=id)

            if not ficha:
                
                return JsonResponse({'valido':'valido'})

    return HttpResponse()               
def guardarreporte(request): 

    context = {}

    if request.method == "POST":

        if request.body:

            body = json.load(request)
            data = body.get('data')
            id = body.get('id')

            if data:

                if id and int(id) > 0:

                    ficha =ConfTablasConfiguracion.objects.get(id_tabla=id)

                else: 

                    ficha = ConfTablasConfiguracion()

                ficha.desc_elemento = data.get('nombre')
                ficha.maneja_lista=0
                ficha.fk_tabla_padre=ConfTablasConfiguracion.objects.get(valor_elemento="Reportes_topicos")
                ficha.maneja_lista=0
                ficha.mostrar_en_combos=0
                ficha.permite_cambios=1
                ficha.datos_adicional=""
                ficha.tipo_dato=0
                ficha.tipo_elemento=2
                ficha.valor_elemento= data.get('nombre')
                ficha.save()

    context['data'] = ConfTablasConfiguracion.obtenerHijos('Reportes_topicos')
    html_template = loader.get_template( 'rendertop.html' )
    return HttpResponse(html_template.render(context, request))
def render_reports(request): 
    
    context = {}

    if request.method == "POST":

        if(request.body):

            body = json.load(request)
            tipo = body.get('tipo')

            if tipo:

                context['tipo'] = tipo
                context['data'] = ficha_valida()
                html_template = loader.get_template( 'rendertop.html' )
                return HttpResponse(html_template.render(context, request))

        ficha = ConfTablasConfiguracion.obtenerHijos('Reportes_topicos')
        context['data'] = ficha
        html_template = loader.get_template( 'rendertop.html' )
        return HttpResponse(html_template.render(context, request))
