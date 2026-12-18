from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, abort
)

from flask_login import (
    current_user, login_required
)

from functools import wraps

from sqlalchemy import or_

from models import db, User

from analytics import generate_analytics

from prediction import (
    CITIES,
    BLOOD_GROUPS,
    MONTHS,
    YEARS,
    model_is_ready,
    get_model_metrics,
    predict_demand
)


def create_admin_blueprint(
    BloodRequest,
    get_csrf_token,
    validate_csrf
):

    admin = Blueprint(
        "admin",
        __name__,
        url_prefix="/admin"
    )


    # Administrator access protection

    def admin_required(function):

        @wraps(function)
        @login_required
        def decorated_function(*args, **kwargs):

            if current_user.role != "admin":

                abort(403)

            return function(*args, **kwargs)

        return decorated_function


    # Administrator dashboard

    @admin.route("/")
    @admin_required
    def dashboard():

        total_users = User.query.filter(

            User.role.in_(["donor", "recipient"])

        ).count()

        total_donors = User.query.filter_by(

            role="donor"

        ).count()

        total_recipients = User.query.filter_by(

            role="recipient"

        ).count()

        available_donors = User.query.filter_by(

            role="donor",
            available=True

        ).count()

        total_requests = BloodRequest.query.count()

        pending_requests = BloodRequest.query.filter_by(

            status="Pending"

        ).count()

        completed_requests = BloodRequest.query.filter_by(

            status="Completed"

        ).count()

        cancelled_requests = BloodRequest.query.filter_by(

            status="Cancelled"

        ).count()

        recent_requests = BloodRequest.query.order_by(

            BloodRequest.created_at.desc()

        ).limit(5).all()

        recent_users = User.query.filter(

            User.role.in_(["donor", "recipient"])

        ).order_by(

            User.id.desc()

        ).limit(5).all()

        return render_template(

            "admin_dashboard.html",

            user=current_user,

            total_users=total_users,

            total_donors=total_donors,

            total_recipients=total_recipients,

            available_donors=available_donors,

            total_requests=total_requests,

            pending_requests=pending_requests,

            completed_requests=completed_requests,

            cancelled_requests=cancelled_requests,

            recent_requests=recent_requests,

            recent_users=recent_users,

            csrf_token=get_csrf_token()

        )


    # User management

    @admin.route("/users")
    @admin_required
    def users():

        search = request.args.get(

            "search", ""

        ).strip()[:100]

        role = request.args.get(

            "role", "all"

        )

        if role not in [

            "all", "donor", "recipient"

        ]:

            role = "all"

        query = User.query.filter(

            User.role.in_(["donor", "recipient"])

        )

        if role in ["donor", "recipient"]:

            query = query.filter(

                User.role == role

            )

        if search:

            query = query.filter(

                or_(

                    User.name.contains(

                        search, autoescape=True

                    ),

                    User.email.contains(

                        search, autoescape=True

                    ),

                    User.city.contains(

                        search, autoescape=True

                    )

                )

            )

        users_list = query.order_by(

            User.id.desc()

        ).all()

        return render_template(

            "admin_users.html",

            user=current_user,

            users_list=users_list,

            search=search,

            selected_role=role,

            csrf_token=get_csrf_token()

        )


    # Disable donor availability

    @admin.route(

        "/users/<int:user_id>/disable-availability",

        methods=["POST"]

    )
    @admin_required
    def disable_availability(user_id):

        validate_csrf()

        donor = db.session.get(

            User, user_id

        )

        if donor is None:

            abort(404)

        if donor.role != "donor":

            abort(403)

        donor.available = False

        db.session.commit()

        flash(

            "Donor availability disabled successfully.",

            "success"

        )

        return redirect(

            url_for("admin.users")

        )


    # Blood request management

    @admin.route("/requests")
    @admin_required
    def requests():

        status = request.args.get(

            "status", "all"

        )

        valid_statuses = [

            "all",

            "Pending",

            "Completed",

            "Cancelled"

        ]

        if status not in valid_statuses:

            status = "all"

        query = BloodRequest.query

        if status != "all":

            query = query.filter_by(

                status=status

            )

        requests_list = query.order_by(

            BloodRequest.created_at.desc()

        ).all()

        return render_template(

            "admin_requests.html",

            user=current_user,

            requests_list=requests_list,

            selected_status=status,

            csrf_token=get_csrf_token()

        )


    # Update blood request status

    @admin.route(

        "/requests/<int:request_id>/status",

        methods=["POST"]

    )
    @admin_required
    def update_request_status(request_id):

        validate_csrf()

        blood_request = db.session.get(

            BloodRequest,

            request_id

        )

        if blood_request is None:

            abort(404)

        new_status = request.form.get(

            "status"

        )

        if new_status not in [

            "Completed",

            "Cancelled"

        ]:

            abort(400)

        if blood_request.status != "Pending":

            flash(

                "Only pending requests can be updated.",

                "error"

            )

            return redirect(

                url_for("admin.requests")

            )

        blood_request.status = new_status

        db.session.commit()

        flash(

            "Demo request status updated successfully.",

            "success"

        )

        return redirect(

            url_for("admin.requests")

        )


    # Phase 9 - Analytics

    @admin.route("/analytics")
    @admin_required
    def analytics():

        analytics_data = generate_analytics(

            BloodRequest

        )

        return render_template(

            "analytics.html",

            user=current_user,

            data=analytics_data,

            csrf_token=get_csrf_token()

        )


    # Phase 10 - Machine Learning Predictions

    @admin.route(

        "/predictions",

        methods=["GET", "POST"]

    )
    @admin_required
    def predictions():

        result = None

        metrics = get_model_metrics()

        ready = model_is_ready()

        selected_city = "Chennai"

        selected_group = "O+"

        selected_month = 1

        selected_year = 2027

        if request.method == "POST":

            validate_csrf()

            if not ready:

                flash(

                    "Train the ML model before predicting.",

                    "error"

                )

                return redirect(

                    url_for("admin.predictions")

                )

            selected_city = request.form.get(

                "city", ""

            )

            selected_group = request.form.get(

                "blood_group", ""

            )

            try:

                selected_month = int(

                    request.form.get("month", "")

                )

                selected_year = int(

                    request.form.get("year", "")

                )

                result = predict_demand(

                    selected_city,

                    selected_group,

                    selected_month,

                    selected_year

                )

                flash(

                    "Simulated prediction generated successfully!",

                    "success"

                )

            except ValueError:

                flash(

                    "Please select valid prediction inputs.",

                    "error"

                )

                return redirect(

                    url_for("admin.predictions")

                )

            except Exception:

                from flask import current_app

                current_app.logger.exception(

                    "ML prediction failed"

                )

                flash(

                    "Prediction failed. Check the server terminal.",

                    "error"

                )

                return redirect(

                    url_for("admin.predictions")

                )

        return render_template(

            "predictions.html",

            user=current_user,

            cities=CITIES,

            blood_groups=BLOOD_GROUPS,

            months=MONTHS,

            years=YEARS,

            metrics=metrics,

            model_ready=ready,

            result=result,

            selected_city=selected_city,

            selected_group=selected_group,

            selected_month=selected_month,

            selected_year=selected_year,

            csrf_token=get_csrf_token()

        )


    return admin