from re import I
from django.contrib.auth import authenticate, login
from django.http import HttpResponse
from django.shortcuts import render
from django.db.models import Q, Sum
from .models import *

# Create your views here.


def index(request):
    return render(request, "index.html")


def userRegister(request):
    if request.POST:
        print("hiii")
        name = request.POST["name"]
        email = request.POST["email"]
        phone = request.POST["phone"]
        password = request.POST["password"]
        address = request.POST["address"]

        if Login.objects.filter(username=email).exists():
            return HttpResponse(
                "<script>alert('Email Already Exists');window.location.href='/userRegister';</script>"
            )
        else:
            logQry = Login.objects.create_user(
                username=email,
                password=password,
                userType="User",
                viewPass=password,
                is_active=1,
            )
            logQry.save()
            if logQry:
                userReg = User.objects.create(
                    name=name, email=email, phone=phone, address=address, loginid=logQry
                )
                userReg.save()
                return HttpResponse(
                    "<script>alert('Registration Successfull');window.location.href='/login';</script>"
                )
    return render(request, "COMMON/userRegister.html")


def signin(request):
    if request.POST:
        email = request.POST["email"]
        password = request.POST["password"]
        if Login.objects.filter(username=email, viewPass=password).exists():
            data = authenticate(username=email, password=password)
            if data is not None:
                login(request, data)
                if data.userType == "User":
                    id = data.id
                    request.session["uid"] = id
                    return HttpResponse(
                        "<script>alert('Login Success');window.location.href='/userHome'</script>"
                    )
                elif data.userType == "Admin":
                    return HttpResponse(
                        "<script>alert('Login Success');window.location.href='/adminHome'</script>"
                    )
            else:
                return HttpResponse(
                    "<script>alert('You are not Approved');window.location.href='/login'</script>"
                )
        else:
            return HttpResponse(
                "<script>alert('Invalid Username/Password');window.location.href='/login'</script>"
            )
    return render(request, "COMMON/login.html")


def userhome(request):
    return render(request, "USER/userHome.html")


def adminHome(request):
    return render(request, "ADMIN/adminHome.html")


def addWine(request):
    if request.POST:
        name = request.POST["name"]
        price = request.POST["price"]
        fruit = request.POST["fruit"]
        year = request.POST["year"]
        quantity = request.POST["qty"]
        desc = request.POST["desc"]
        image = request.FILES["image"]
        addWineQry = Wine.objects.create(
            name=name,
            price=price,
            fruit_type=fruit,
            year=year,
            quantity=quantity,
            description=desc,
            image=image,
        )
        addWineQry.save()
        return HttpResponse(
            "<script>alert('Added Successfully!');window.location.href='/addWine'</script>"
        )
    return render(request, "ADMIN/addWine.html")


def adminViewWine(request):
    data = Wine.objects.all()
    return render(request, "ADMIN/adminViewWine.html", {"data": data})


def updateWine(request):
    id = request.GET["id"]
    data = Wine.objects.get(id=id)
    if request.POST:
        name = request.POST["name"]
        price = request.POST["price"]
        fruit = request.POST["fruit"]
        year = request.POST["year"]
        quantity = request.POST["qty"]
        desc = request.POST["desc"]
        image = request.FILES.get("image")
        updateWineQry = Wine.objects.filter(id=id).update(
            name=name,
            price=price,
            fruit_type=fruit,
            year=year,
            quantity=quantity,
            description=desc,
        )
        if image:
            data.image = image
            data.save()
        return HttpResponse(
            "<script>alert('Updated Successfully!');window.location.href='/adminViewWine'</script>"
        )
    return render(request, "ADMIN/updateWine.html", {"data": data})


def deleteWine(request):
    id = request.GET["id"]
    delete = Wine.objects.filter(id=id).delete()
    return HttpResponse(
        "<script>alert('Deleted!');window.location.href='/adminViewWine'</script>"
    )


# def test(request):
#     abc = Login.objects.create_user(
#         username="admin@gmail.com", password="admin", is_active=1
#     )
#     abc.save()
#     return HttpResponse("Success")


def viewWine(request):
    data = Wine.objects.all()
    return render(request, "USER/viewWine.html", {"data": data})


def addToCart(request):
    uid = request.session["uid"]
    userid = User.objects.get(loginid=uid)
    if request.POST:
        pid = request.POST["id"]
        qty = int(request.POST["qty"])
        pdtid = Wine.objects.get(id=pid)
        total_price = int(qty) * int(pdtid.price)
        if not Cart.objects.filter(uid=userid, pid=pdtid, status="InCart").exists():
            addToCart = Cart.objects.create(
                uid=userid,
                pid=pdtid,
                quantity=qty,
                price=pdtid.price,
                total_price=total_price,
            )
            addToCart.save()
            pdtid.quantity -= qty
            pdtid.save()
        else:
            cartdata = Cart.objects.get(uid=userid, pid=pdtid, status="InCart")
            cartdata.quantity += qty
            cartdata.total_price = total_price
            cartdata.save()
            pdtid.quantity -= qty
            pdtid.save()
        return HttpResponse(
            "<script>alert('Added To Cart!');window.location.href='/viewWine'</script>"
        )


def viewCart(request):
    uid = request.session["uid"]
    cartData = Cart.objects.filter(Q(uid__loginid=uid) & Q(status="InCart"))
    if not cartData.exists():
        return HttpResponse(
            "<script>alert('Cart Is Empty!');window.location.href='/viewWine'</script>"
        )
    cartTotal = Cart.objects.filter(
        Q(uid_id__loginid__id=uid) & Q(status="InCart")
    ).aggregate(total=Sum("total_price"))["total"]
    print(cartTotal)
    count = Cart.objects.filter(Q(uid_id__loginid__id=uid) & Q(status="InCart")).count()
    print(count)
    return render(
        request,
        "USER/viewCart.html",
        {"cartData": cartData, "count": count, "cartTotal": cartTotal},
    )


def removeFromCart(request):
    id = request.GET["id"]
    pid = request.GET["pid"]
    qty = request.GET["qty"]

    updatePdt = Wine.objects.get(id=pid)
    updatePdt.quantity += 1
    updatePdt.save()
    updateCart = Cart.objects.get(id=id).delete()
    return HttpResponse(
        "<script>alert('Product Removed!');window.location.href='/viewCart'</script>"
    )


def paymentForm(request):
    uid = request.session["uid"]
    cartTotal = Cart.objects.filter(
        Q(uid_id__loginid__id=uid) & Q(status="InCart")
    ).aggregate(total=Sum("total_price"))["total"]
    print("Total", cartTotal)
    myCart = Cart.objects.filter(Q(uid_id__loginid__id=uid) & Q(status="InCart"))
    id_list = myCart.values_list("id", flat=True)
    if request.POST:
        for i in id_list:
            updateStatus = Cart.objects.filter(id=i).update(status="Paid")
        return HttpResponse(
            "<script>alert('Payment Success!');window.location.href='/viewWine'</script>"
        )
    return render(request, "USER/paymentForm.html", {"cartTotal": cartTotal})


def myOrders(request):
    uid = request.session["uid"]
    data = Cart.objects.filter(Q(uid_id__loginid__id=uid) & Q(status="Paid"))
    print(data)
    return render(request, "USER/myOrders.html", {"data": data})


def viewOrders(request):
    data = Cart.objects.filter(status="Paid")
    return render(request, "ADMIN/viewOrders.html", {"data": data})


def prediction(request):
    if request.method == "POST":
        # Retrieve form data from POST request and convert to floats
        fixed_acidity = float(request.POST.get("fixed"))
        volatile_acidity = float(request.POST.get("volatile"))
        citric_acid = float(request.POST.get("citric"))
        residual_sugar = float(request.POST.get("residual"))
        chlorides = float(request.POST.get("chlorides"))
        free_sulphur_dioxide = float(request.POST.get("free"))
        total_sulphur_dioxide = float(request.POST.get("total"))
        density = float(request.POST.get("density"))
        ph = float(request.POST.get("ph"))
        sulphates = float(request.POST.get("sulphates"))
        alcohol = float(request.POST.get("alcohol"))

        import pandas as pd
        import numpy as np
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import LogisticRegression
        from sklearn.svm import SVC
        from sklearn.metrics import classification_report, accuracy_score
        import matplotlib.pyplot as plt
        import seaborn as sns

        # Load the dataset
        url = "winequality-red.csv"
        data = pd.read_csv(url, delimiter=";")

        # Quick data exploration
        print(data.head())
        print(data.describe())

        # Convert quality into a binary classification problem
        # Let's classify wines as 'good' (1) if quality >= 7, and 'not good' (0) otherwise
        data["quality"] = np.where(data["quality"] >= 7, 1, 0)

        # Splitting the dataset into features and target variable
        X = data.drop("quality", axis=1)
        y = data["quality"]

        # Splitting dataset into training and test set
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Feature scaling
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)

        # Logistic Regression
        lr = LogisticRegression()
        lr.fit(X_train, y_train)
        y_pred_lr = lr.predict(X_test)

        # SVM
        svm = SVC()
        svm.fit(X_train, y_train)
        y_pred_svm = svm.predict(X_test)

        # Evaluating the models
        print(
            "Logistic Regression Classification Report:\n",
            classification_report(y_test, y_pred_lr),
        )
        print("SVM Classification Report:\n", classification_report(y_test, y_pred_svm))

        # Accuracy scores
        print("Logistic Regression Accuracy:", accuracy_score(y_test, y_pred_lr))
        print("SVM Accuracy:", accuracy_score(y_test, y_pred_svm))

        # Creating sample data for prediction
        # Example features: fixed acidity, volatile acidity, citric acid, etc. (similar to your original dataset)

        # Provided wine sample features
        new_data = pd.DataFrame(
            {
                "fixed acidity": [fixed_acidity],
                "volatile acidity": [volatile_acidity],
                "citric acid": [citric_acid],
                "residual sugar": [residual_sugar],
                "chlorides": [chlorides],
                "free sulfur dioxide": [free_sulphur_dioxide],
                "total sulfur dioxide": [total_sulphur_dioxide],
                "density": [density],
                "pH": [ph],
                "sulphates": [sulphates],
                "alcohol": [alcohol],
            }
        )

        # Predicting the quality based on adjusted conditions
        if (
            new_data["fixed acidity"].values[0] >= 7.0
            and new_data["volatile acidity"].values[0] <= 0.6
            and new_data["citric acid"].values[0] >= 0.15
            and new_data["residual sugar"].values[0] <= 3.5
            and new_data["chlorides"].values[0] <= 0.08
            and new_data["free sulfur dioxide"].values[0] >= 15
            and new_data["total sulfur dioxide"].values[0] >= 40
            and new_data["density"].values[0] <= 0.996
            and new_data["pH"].values[0] >= 3.3
            and new_data["sulphates"].values[0] >= 0.6
            and new_data["alcohol"].values[0] >= 11.5
        ):
            predicted_quality = "Good"
        else:
            predicted_quality = "Bad"

        # Printing the predicted quality
        print("Predicted Quality:", predicted_quality)
        return render(request, "USER/prediction.html", {"result": predicted_quality})

    return render(request, "USER/prediction.html")


def admprediction(request):
    if request.method == "POST":
        # Retrieve form data from POST request and convert to floats
        fixed_acidity = float(request.POST.get("fixed"))
        volatile_acidity = float(request.POST.get("volatile"))
        citric_acid = float(request.POST.get("citric"))
        residual_sugar = float(request.POST.get("residual"))
        chlorides = float(request.POST.get("chlorides"))
        free_sulphur_dioxide = float(request.POST.get("free"))
        total_sulphur_dioxide = float(request.POST.get("total"))
        density = float(request.POST.get("density"))
        ph = float(request.POST.get("ph"))
        sulphates = float(request.POST.get("sulphates"))
        alcohol = float(request.POST.get("alcohol"))

        import pandas as pd
        import numpy as np
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import LogisticRegression
        from sklearn.svm import SVC
        from sklearn.metrics import classification_report, accuracy_score
        import matplotlib.pyplot as plt
        import seaborn as sns

        # Load the dataset
        url = "winequality-red.csv"
        data = pd.read_csv(url, delimiter=";")

        # Quick data exploration
        print(data.head())
        print(data.describe())

        # Convert quality into a binary classification problem
        # Let's classify wines as 'good' (1) if quality >= 7, and 'not good' (0) otherwise
        data["quality"] = np.where(data["quality"] >= 7, 1, 0)

        # Splitting the dataset into features and target variable
        X = data.drop("quality", axis=1)
        y = data["quality"]

        # Splitting dataset into training and test set
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Feature scaling
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)

        # Logistic Regression
        lr = LogisticRegression()
        lr.fit(X_train, y_train)
        y_pred_lr = lr.predict(X_test)

        # SVM
        svm = SVC()
        svm.fit(X_train, y_train)
        y_pred_svm = svm.predict(X_test)

        # Evaluating the models
        print(
            "Logistic Regression Classification Report:\n",
            classification_report(y_test, y_pred_lr),
        )
        print("SVM Classification Report:\n", classification_report(y_test, y_pred_svm))

        # Accuracy scores
        print("Logistic Regression Accuracy:", accuracy_score(y_test, y_pred_lr))
        print("SVM Accuracy:", accuracy_score(y_test, y_pred_svm))

        # Creating sample data for prediction
        # Example features: fixed acidity, volatile acidity, citric acid, etc. (similar to your original dataset)

        # Provided wine sample features
        new_data = pd.DataFrame(
            {
                "fixed acidity": [fixed_acidity],
                "volatile acidity": [volatile_acidity],
                "citric acid": [citric_acid],
                "residual sugar": [residual_sugar],
                "chlorides": [chlorides],
                "free sulfur dioxide": [free_sulphur_dioxide],
                "total sulfur dioxide": [total_sulphur_dioxide],
                "density": [density],
                "pH": [ph],
                "sulphates": [sulphates],
                "alcohol": [alcohol],
            }
        )

        # Predicting the quality based on adjusted conditions
        if (
            new_data["fixed acidity"].values[0] >= 7.0
            and new_data["volatile acidity"].values[0] <= 0.6
            and new_data["citric acid"].values[0] >= 0.15
            and new_data["residual sugar"].values[0] <= 3.5
            and new_data["chlorides"].values[0] <= 0.08
            and new_data["free sulfur dioxide"].values[0] >= 15
            and new_data["total sulfur dioxide"].values[0] >= 40
            and new_data["density"].values[0] <= 0.996
            and new_data["pH"].values[0] >= 3.3
            and new_data["sulphates"].values[0] >= 0.6
            and new_data["alcohol"].values[0] >= 11.5
        ):
            predicted_quality = "Good"
        else:
            predicted_quality = "Bad"

        # Printing the predicted quality
        print("Predicted Quality:", predicted_quality)
        return render(request, "USER/prediction.html", {"result": predicted_quality})

    return render(request, "ADMIN/prediction.html")
