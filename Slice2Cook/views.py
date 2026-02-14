from urllib import request
from django.shortcuts import render,redirect
from . models import *
from django.contrib import messages
from vegadmin.models import *
from Deliverapp.models import *
global amount

from Easyveg.settings import RAZORPAY_API_KEY, RAZORPAY_API_SECRET_KEY
import razorpay

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from markupsafe import Markup, escape
import google.generativeai as genai
from google.api_core.exceptions import NotFound
import html
import os
import re
# Create your views here.
def index(request):
    return render(request,"index.html")
def userlog(request):
    if request.method=="POST":
        try:
            # name=request.POST.get("name")
            email=request.POST.get("email")
            password=request.POST.get("password")
            log=user_registration.objects.get(email=email,password=password)
            # request.session['name']=log.name
            request.session['id']=log.id
            return redirect("plist")
        except user_registration.DoesNotExist as e :
            messages.info(request,'invalid login')
    return render(request,"user/userlog.html")
def userreg(request):
    if request.method=="POST":
        name=request.POST.get("name")
        email=request.POST.get("email")
        password=request.POST.get("password")
        confirmpassword=request.POST.get("confirmpassword")
        state=request.POST.get("state")
        district=request.POST.get("district")
        address=request.POST.get("address")
        pincode=request.POST.get("pincode")
        phonenumber=request.POST.get("phonenumber")
        if password==confirmpassword:
            if user_registration.objects.filter(email=email).exists():
                messages.info(request,'This email is alresdy in use')
            elif user_registration.objects.filter(phonenumber=phonenumber).exists():
                messages.info(request,'This number is already in use')
            else :
                userdata=user_registration(name=name,email=email,password=password,state=state,district=district,address=address,pincode=pincode,phonenumber=phonenumber)
                userdata.save()
                return redirect("userlog")
        else:
            messages.info(request,'password not matched')


    return render(request,"user/userreg.html")
def userhome(request):
    return render(request,"user/userhome.html")



# *********************************

def plist(request):
    products = add_items.objects.all()
    return render(request,"product/plist.html",{"products":products})

# def recepie(request):
#     return render(request,"product/recipee.html")

def pdetails(request,eid):
    product = add_items.objects.get(id=eid)
    if request.method == "POST":
        quantity = request.POST.get("quantity")
        delivery_date = request.POST.get("delivery_date")
        suggestions = request.POST.get("suggestions")
        amount = request.POST.get("amount")
        Cutting_Type = request.POST.get("Cutting_Type")
        user=request.session['id']
        product=product.id
        sa=user_booking(user_id=user,product_id=product,quantity=quantity,delivery_date=delivery_date,suggestions=suggestions,amount=amount,
                        Cutting_Type=Cutting_Type)
        sa.save()
        return redirect("plist")
        # Process the booking details here
    return render(request,"product/pdetails.html",{"product":product})
def bdetails(request):
    orders = user_booking.objects.filter(user_id=request.session['id'])
    return render(request,"navbar/bdetails.html",{"orders":orders})
def profile1(request):
    pro = user_registration.objects.get(id=request.session['id'])

    if request.method == "POST" and request.FILES.get('photo'):
        pro.photo = request.FILES['photo']
        pro.save()

    return render(request, "navbar/profile1.html", {"pro": pro})

def cartviews(request):
    ud=request.session['id']
    menu=user_booking.objects.filter(user=ud,payment_status=False)
    sum=0       
    for i in menu:
            sum += int(i.amount) * int(i.quantity)
            global amount
            amount=sum
    return render(request,"navbar/cartview.html",{'menu':menu,'sum':sum})

def cartdel(request,kid):
    carte = user_booking.objects.get(id=kid)
    carte.delete()
    return redirect("cartviews")


client = razorpay.Client(auth=(RAZORPAY_API_KEY, RAZORPAY_API_SECRET_KEY))
def bookingpay(request):
    global amount
    api_key=RAZORPAY_API_KEY
    amt=int(amount)*100
    currency = "INR"
  
    payment_order = client.order.create(dict(amount=amt, currency="INR", payment_capture=1))
    payment_order_id = payment_order['id']
    user_booking.objects.filter(user=request.session['id']).update(payment_status=True)
    return render(request, 'navbar/bookingpay.html', {'a': amount, 'api_key': api_key, 'order_id': payment_order_id})

def editprofile(request):
    
    return render(request,"navbar/editprofile.html")
def deditprof(request,pid):
    user=user_registration.objects.get(id=pid)
    if request.method=="POST":
        user.name=request.POST.get("name")
        user.email=request.POST.get("email")
        user.phonenumber=request.POST.get("phone")
        user.state=request.POST.get("state")
        user.district=request.POST.get("district")
        user.address=request.POST.get("address")
        user.pincode=request.POST.get("pincode")
        user.save()
        return redirect("profile1")
    return render(request,"navbar/editprofile.html",{"user":user})
def about(request):
    return render(request,"navbar/about.html")

# -----------------------------------------------EMPLOYEE--------------------------------------------------------------------

def emplog(request):
    
    if request.method=="GET":
      return render(request,"employee/emplog.html")
    else:
        try:
            email=request.POST.get('email')
            password=request.POST.get('password')
            error_message = NameError
            flag=0
            obj= employee_registration.objects.get(email=email)
            print(obj.email,obj.password)
            if obj and obj.adminapprove==1 :
                print("logged in")
                if(password==obj.password):
                    request.session['email']=obj.email
                    request.session['id']=obj.id
                    return redirect("emphome")
                else:
                    messages.info(request,'email or password INVALID !!!')
                    # error_message = 'email or password INVALID !!!'
                    return render(request,"employee/emplog.html",{'error':error_message})
            else:
                if obj.adminapprove==0:
                    # error_message="Admin permission required"
                    # messages.info(request,'Admin permission required')
                    messages.info(request,'Your Request is not accepted yet.Please wait..🙏')



        except employee_registration.DoesNotExist as e:
            # error_message = 'Email or password INVALID !!!'
            messages.info(request,'Email or password INVALID !!!')

            return render(request,"employee/emplog.html",{'error':error_message})
    return render(request,"employee/emplog.html",{'error':error_message})


def empreg(request):
    if request.method=="POST":
        firstname=request.POST.get("firstname")
        lastname=request.POST.get("lastname")
        phonenumber=request.POST.get("phonenumber")
        email=request.POST.get("email")
        idproof=request.FILES.get("idproof")
        username=request.POST.get("username")
        password=request.POST.get("password")
        confirmpassword=request.POST.get("confirmpassword")
        address=request.POST.get("address")
        if password==confirmpassword:
            if employee_registration.objects.filter(email=email).exists():
                messages.info(request,'Thiis email is already in use')
            elif  employee_registration.objects.filter(phonenumber=phonenumber).exists():
                  messages.info(request,'The number is already in use')
            else:
                userdata=employee_registration(firstname=firstname,lastname=lastname,
                                           phonenumber=phonenumber,email=email,idproof=idproof,
                                           username=username,password=password,address=address)
                userdata.save()
                messages.info(request,'Sccessfully Registered')

                return redirect("empadpage")
        else:
            messages.info(request,'password not matched')
    
    return render(request,"employee/empreg.html")
def empadpage(request):
    return render(request,"employee/emapprove.html")
# def emphome(request):  
#     EM=employee_registration.objects.get(id=request.session['id'])
#     ub=user_booking.objects.filter(Employee=request.session['id'])
#     if request.method == 'POST':
#         booking_id = request.POST.get('booking_id')
#         status = request.POST.get('status')

#         booking = user_booking.objects.get(
#                  id=booking_id,
#                  Employee=request.session['id']
#                    )
#         booking.employee_work_status = status
#         booking.save()

#         return JsonResponse({'success': True})
#     return render(request,"employee/emphome.html",{'em':EM,'ub':ub})


from django.shortcuts import render, redirect

def emphome(request):
    EMs = employee_registration.objects.get(id=request.session['id'])

    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        status = request.POST.get('status')

        booking = user_booking.objects.get(
            id=booking_id,
            Employee=EMs
        )
        booking.employee_work_status = status
        booking.save()

        return redirect('emphome')  # reload page

    ub = user_booking.objects.filter(Employee=EMs)
    return render(request, "employee/emphome.html", {
        'em': EMs,
        'ub': ub
    })
    
    
@csrf_exempt
def update_availability(request):
    if request.method == "POST":
        status = request.POST.get('status')  # "true" or "false"
        emp = employee_registration.objects.get(id=request.session['id'])

        emp.is_available = True if status == "true" else False
        emp.save()

        return JsonResponse({'success': True})
    
def empprofile(request):
    emppro = employee_registration.objects.get(id=request.session['id'])
    return render(request,"employee/empprofile.html",{"pro":emppro})
def eeditprof(request,eeid):
    employee=employee_registration.objects.get(id=eeid)
    if request.method=="POST":
        employee.firstname=request.POST.get("firstname")
        employee.lastname=request.POST.get("lastname")
        employee.email=request.POST.get("email")
        employee.phonenumber=request.POST.get("phonenumber")
        employee.address=request.POST.get("address")
        employee.save()
        return redirect("empprofile")
    return render(request,"employee/editprofile2.html",{"employee":employee})
def editprofile2(request):   
    return render(request,"navbar/editprofile2.html")


# views.py
from django.shortcuts import render
from django.utils.safestring import mark_safe
from django.utils.html import escape
import google.generativeai as genai
from google.api_core.exceptions import NotFound
import html
import os
import re

# Your API key (make sure to keep this secure)
API_KEY = "AIzaSyDo5-EzNIUsDbDueFBDa2cwOv2VOXTATFk"
DEFAULT_MODEL_CANDIDATES: tuple[str, ...] = ()

def _format_inline(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)
    return text

def render_recipe_html(recipe_text: str) -> str:
    if not recipe_text:
        return "<p>No recipe returned.</p>"

    lines = recipe_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    parts: list[str] = []
    paragraph_lines: list[str] = []
    list_items: list[str] = []
    in_code = False
    code_lines: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph_lines
        if not paragraph_lines:
            return
        text = html.escape("\n".join(paragraph_lines).strip())
        text = _format_inline(text).replace("\n", "<br>")
        parts.append(f"<p>{text}</p>")
        paragraph_lines = []

    def flush_list() -> None:
        nonlocal list_items
        if not list_items:
            return
        parts.append("<ul>" + "".join(f"<li>{item}</li>" for item in list_items) + "</ul>")
        list_items = []

    def flush_code() -> None:
        nonlocal code_lines
        if not code_lines:
            return
        code = html.escape("\n".join(code_lines).rstrip())
        parts.append(f"<pre><code>{code}</code></pre>")
        code_lines = []

    for raw in lines:
        line = raw.rstrip("\n")
        stripped = line.strip()

        if stripped.startswith("```"):
            if in_code:
                in_code = False
                flush_code()
            else:
                flush_paragraph()
                flush_list()
                in_code = True
            continue

        if in_code:
            code_lines.append(line)
            continue

        if not stripped:
            flush_paragraph()
            flush_list()
            continue

        heading_match = re.match(r"^\s*#{1,6}\s+(.*)$", line)
        if heading_match:
            flush_paragraph()
            flush_list()
            title = _format_inline(html.escape(heading_match.group(1).strip()))
            parts.append(f"<h3>{title}</h3>")
            continue

        list_match = re.match(r"^\s*(?:[-*]|\d+\.)\s+(.*)$", line)
        if list_match:
            flush_paragraph()
            item = _format_inline(html.escape(list_match.group(1).strip()))
            list_items.append(item)
            continue

        paragraph_lines.append(line)

    flush_paragraph()
    flush_list()
    flush_code()

    if not parts:
        return "<p>No recipe returned.</p>"

    return "".join(parts)

def _normalize_model_name(name: str) -> str:
    return name.removeprefix("models/")

def _pick_available_text_model() -> str | None:
    try:
        for model in genai.list_models():
            if "generateContent" in getattr(model, "supported_generation_methods", []):
                model_name = _normalize_model_name(getattr(model, "name", ""))
                if model_name:
                    return model_name
    except Exception:
        return None
    return None

def _list_available_text_models() -> list[str]:
    try:
        models = []
        for model in genai.list_models():
            if "generateContent" in getattr(model, "supported_generation_methods", []):
                model_name = _normalize_model_name(getattr(model, "name", ""))
                if model_name and model_name not in models:
                    models.append(model_name)
        return models
    except Exception:
        return []

def _build_prompt(user_text: str, mode: str) -> str:
    mode = (mode or "auto").strip().lower()

    if mode == "auto":
        mode = "ingredients" if "," in user_text else "dish"

    if mode == "ingredients":
        ingredients = [s.strip() for s in user_text.split(",") if s.strip()]
        items = ", ".join(ingredients) if ingredients else user_text.strip()
        return (
            "Create a clear, practical recipe using the following ingredients: "
            f"{items}.\n\n"
            "Include:\n"
            "- A short title\n"
            "- Prep time and cook time\n"
            "- Ingredients with quantities\n"
            "- Step-by-step instructions\n"
            "- Optional substitutions\n"
        )

    return (
        f"Create a clear, practical recipe for: {user_text.strip()}.\n\n"
        "Include:\n"
        "- Prep time and cook time\n"
        "- Ingredients with quantities\n"
        "- Step-by-step instructions\n"
        "- Optional substitutions\n"
    )

def generate_recipe(user_text: str, mode: str) -> str:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY", API_KEY))

    env_model = (os.getenv("MODEL_NAME") or "").strip()
    available_models = _list_available_text_models()
    chosen_model = env_model or _pick_available_text_model()

    if not chosen_model and not available_models and not DEFAULT_MODEL_CANDIDATES:
        raise NotFound("No supported model found. Set MODEL_NAME to a supported model from list_models().")

    prompt = _build_prompt(user_text, mode)

    tried_models = []
    candidates = [m for m in [chosen_model, *available_models, *DEFAULT_MODEL_CANDIDATES] if m]
    for model_name in candidates:
        if model_name in tried_models:
            continue
        tried_models.append(model_name)
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return render_recipe_html(getattr(response, "text", ""))
        except NotFound:
            continue

    raise NotFound(
        "No available model found for recipe generation. "
        f"Tried: {', '.join(tried_models)}. Set MODEL_NAME to a supported model from list_models()."
    )

def recepie(request):
    recipe = None
    ingredients_value = ""
    mode_value = "auto"

    if request.method == "POST":
        user_input = request.POST.get("ingredients", "")
        ingredients_value = user_input
        mode_value = request.POST.get("mode", "auto")
        try:
            recipe = generate_recipe(user_input, mode_value)
        except NotFound as e:
            recipe = (
                "<p><strong>Model not found.</strong> Try setting <code>MODEL_NAME</code> to a supported model. "
                f"Details: {escape(str(e))}</p>"
            )
        except Exception as e:
            recipe = f"<p><strong>Error:</strong> {escape(str(e))}</p>"

    context = {
        "recipe": mark_safe(recipe) if recipe else None,
        "ingredients_value": ingredients_value,
        "mode_value": mode_value,
    }
    return render(request, "product/recepie.html", context)


def ass_deliveryman(request, aid):
    pro = user_booking.objects.get(id=aid)
    em = delivery_registration.objects.all()

    if request.method == "POST":
        em_id = request.POST.get("category")  # employee id from form

        pro.Delivery_id = em_id   # ✅ assign employee to THIS order only
        pro.assing_status = True  # ✅ mark as assigned
        pro.save()                # ✅ save only this row

        # messages.success(request, 'Delivery Assigned Successfully')
        return redirect("emphome")  

    return render(request, "employee/ass_deliveryman.html", {
        'u': pro,
        'em': em
    })
    
    
