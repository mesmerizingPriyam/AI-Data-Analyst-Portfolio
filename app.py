import streamlit as st
import pandas as pd
import plotly.express as px
from modules.data_loader import load_data
from modules.data_profiler import generate_profile
from modules.data_cleaner import clean_data
from modules.visualization import create_chart
from modules.ai_agent import run_data_analyst_agent
from services.ollama_client import generate_insights

from modules.query_planner import generate_query_plan
from modules.query_engine import execute_query
from modules.query_validator import validate_query_plan
from modules.answer_generator import explain_result
from modules.dashboard_generator import (
    detect_columns,
    generate_kpis,
    generate_charts
)
from modules.statistical_analysis import (
    get_statistical_summary,
    get_correlation_matrix,
    detect_outliers,
    get_monthly_trend
)
from modules.predictive_analysis import train_prediction_model


from modules.ai_dashboard import generate_dashboard_plan
from modules.report_generator import create_business_report

# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# PREMIUM SAAS APPLICATION STYLING
st.markdown("""
<style>
:root { --bg:#0b1220; --panel:#151f32; --panel2:#1b2940; --border:#293a55; --text:#edf2ff; --muted:#91a2bd; --purple:#8b5cf6; --blue:#5265ff; --cyan:#38bdf8; }
.stApp { background: radial-gradient(circle at 80% 0%, #172442 0%, #0b1220 48%, #0b1220 100%) !important; color:var(--text); }
[data-testid="stDecoration"] { display:none !important; }
[data-testid="stHeader"] { background:transparent !important; }
.block-container { max-width:1600px; padding-top:1.25rem !important; padding-bottom:3rem; }
[data-testid="stSidebar"] { background:#101a2c !important; border-right:1px solid var(--border); }
[data-testid="stSidebar"] .block-container { padding-top:1.4rem; }
h1,h2,h3,h4 { color:#f1f5f9 !important; letter-spacing:-.45px; }
p,label { color:#c3cee0; }
.stButton>button,.stDownloadButton>button { background:linear-gradient(100deg,#6555ed,#3975f5); color:white; border:1px solid transparent; border-radius:10px; font-weight:650; min-height:42px; transition:all .18s ease; }
.stButton>button:hover,.stDownloadButton>button:hover { border-color:#a5b4fc; color:white; filter:brightness(1.1); transform:translateY(-1px); }
[data-testid="stMetric"] { background:linear-gradient(145deg,#1b2940,#141f32); border:1px solid var(--border); border-radius:14px; padding:17px; }
[data-testid="stMetricLabel"] { color:#a7b6cc !important; }
[data-testid="stMetricValue"] { color:#fff !important; }
[data-testid="stDataFrame"] { border:1px solid var(--border); border-radius:12px; }
.stTextInput input,.stNumberInput input,.stTextArea textarea { background:#17243a; color:white; border:1px solid #344663; border-radius:9px; }
[data-baseweb="select"]>div { background:#17243a; border-color:#344663; border-radius:9px; }
[data-testid="stFileUploader"] { background:#17243a; border:1px dashed #5969c9; border-radius:12px; padding:12px; }
hr { border-color:var(--border); }
.home-hero { padding:22px 4px 24px; margin-bottom:12px; }
.home-hero .eyebrow { color:#a5a1ff; font-size:11px; font-weight:750; letter-spacing:2.2px; margin-bottom:12px; }
.home-hero h1 { font-size:clamp(34px,4vw,54px); line-height:1.08; letter-spacing:-1.8px; margin:0 0 12px; }
.home-hero h1 span { background:linear-gradient(90deg,#38bdf8,#a78bfa); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.home-hero p { max-width:720px; color:#9fb0c6 !important; font-size:16px; line-height:1.65; }
.landing-hero { padding-top:26px; padding-bottom:26px; }
.upload-panel { background:linear-gradient(135deg,rgba(21,38,61,.95),rgba(17,29,48,.95)); border:1px solid #39436f; border-radius:16px; padding:20px 22px 10px; margin:8px 0 14px; }
.upload-panel-title { color:#f1f5f9; font-size:19px; font-weight:700; margin-bottom:5px; }
.upload-panel-copy { color:#9fb0c6; font-size:13px; }
.feature-card { min-height:150px; background:linear-gradient(145deg,#17263b,#111d30); border:1px solid #2a3e59; border-radius:14px; padding:18px 16px; margin-bottom:10px; transition:border-color .2s ease,transform .2s ease; }
.feature-card:hover { border-color:#8b5cf6; transform:translateY(-2px); }
.feature-icon { color:#a5a1ff; font-size:20px; margin-bottom:9px; }
.feature-number { color:#a5a1ff; font-size:11px; font-weight:800; letter-spacing:1.5px; margin-bottom:12px; }
.feature-title { color:#f1f5f9; font-size:16px; font-weight:750; margin-bottom:7px; }
.feature-copy { color:#9fb0c6; font-size:12px; line-height:1.55; }
.landing-card { min-height:165px; }
</style>
""", unsafe_allow_html=True)


# Apply navigation requests before the radio widget is instantiated.
if "pending_workspace" in st.session_state:
    st.session_state["workspace_navigation"] = st.session_state.pop("pending_workspace")

# PREMIUM SIDEBAR NAVIGATION
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 8px 0 18px 0;">
            <div style="font-size: 30px;">🤖</div>
            <div style="font-size: 21px; font-weight: 750; color: #F1F5F9;">
                AI Data Analyst
            </div>
            <div style="font-size: 11px; letter-spacing: 1.5px; color: #7DD3FC;">
                INTELLIGENCE WORKSPACE
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("#### WORKSPACE")

    page = st.radio(
        "Navigation",
        ["Home", "Explore Data", "Visualize", "Ask AI", "Predict", "Reports"],
        label_visibility="collapsed",
        key="workspace_navigation"
    )

    st.markdown("---")
    st.markdown("#### YOUR DATA")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel",
        type=["csv", "xlsx", "xls"],
        help="Upload a dataset to unlock the analytics workspace.",
        key="sidebar_dataset_uploader"
    )

    if uploaded_file:
        st.session_state["demo_mode"] = False
        upload_key = f"{uploaded_file.name}:{uploaded_file.size}"
        if st.session_state.get("active_upload_key") != upload_key:
            st.session_state["active_upload_key"] = upload_key
            for result_key in [
                "cleaned_df", "business_report_pdf",
                "ai_dashboard_plan", "agent_output"
            ]:
                st.session_state.pop(result_key, None)

    if st.button("Explore sample dataset", use_container_width=True):
        st.session_state["demo_mode"] = True
        st.session_state.pop("cleaned_df", None)
        st.rerun()

    st.markdown("---")
    st.caption("AI ENGINE")
    st.markdown("🟢 Local analytics enabled")
    st.caption("Ollama is required for AI-powered features.")

# MAIN WORKSPACE\n# SAMPLE DATASET FOR FIRST-TIME VISITORS
def create_sample_dataset():
    return pd.DataFrame({
        "Order_Date": pd.date_range("2025-01-01", periods=60, freq="D"),
        "Region": ["North", "South", "East", "West"] * 15,
        "Category": ["Electronics", "Furniture", "Office Supplies"] * 20,
        "Product": ["Laptop", "Chair", "Printer", "Monitor", "Desk"] * 12,
        "Quantity": [2, 4, 3, 5, 1, 6] * 10,
        "Revenue_INR": [24000, 12000, 9000, 18000, 7000, 30000] * 10,
        "Cost_INR": [18000, 8000, 6500, 13000, 5000, 22000] * 10,
        "Profit_INR": [6000, 4000, 2500, 5000, 2000, 8000] * 10,
        "Channel": ["Online", "Retail", "Partner"] * 20,
        "Order_Status": ["Delivered", "Delivered", "Pending"] * 20
    })

# LOAD DATA AND DISPLAY SELECTED WORKSPACE
if not uploaded_file and page == "Home":
    uploaded_file = st.session_state.get("home_dataset_uploader")

if uploaded_file or st.session_state.get("demo_mode", False):
    try:
        if uploaded_file:
            df = load_data(uploaded_file)
            dataset_name = uploaded_file.name
        else:
            df = create_sample_dataset()
            dataset_name = "Sample Retail Sales Dataset"

        profile = generate_profile(df)
        analysis_df = st.session_state.get("cleaned_df", df)

        st.markdown(
            f"""
            <div style="padding: 10px 14px; background: #12243A;
                        border: 1px solid #24415F; border-radius: 10px;
                        margin-bottom: 18px;">
                <span style="color: #7DD3FC; font-weight: 650;">ACTIVE DATASET</span>
                <span style="color: #E2E8F0;"> &nbsp; {dataset_name}</span>
                <span style="color: #94A3B8;"> &nbsp;·&nbsp; {len(df):,} rows
                &nbsp;·&nbsp; {len(df.columns):,} columns</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        if page == "Home":
            st.markdown("""
            <div class="home-hero">
                <div class="eyebrow">YOUR INTELLIGENCE WORKSPACE</div>
                <h1>Turn data into <span>decisions.</span></h1>
                <p>One workspace to explore, visualize, predict and understand your business data.</p>
            </div>
            """, unsafe_allow_html=True)

            numeric_cols = analysis_df.select_dtypes(include="number").columns.tolist()
            metric_cols = st.columns(4)
            metric_cols[0].metric("Total records", f"{len(analysis_df):,}")
            metric_cols[1].metric("Data fields", f"{len(analysis_df.columns):,}")
            metric_cols[2].metric("Duplicate rows", f"{int(analysis_df.duplicated().sum()):,}")
            metric_cols[3].metric("Missing cells", f"{int(analysis_df.isna().sum().sum()):,}")

            st.markdown("### Your workspace")
            st.caption("Choose a tool to continue working with your active dataset.")
            action_specs = [
                ("Explore Data", "Inspect columns, quality, statistics and clean your data.", "Open data explorer"),
                ("Visualize", "Build interactive charts and auto-generated dashboards.", "Create visualizations"),
                ("Ask AI", "Ask questions, generate insights and run the AI analyst agent.", "Ask your data"),
                ("Predict", "Train machine-learning models and evaluate predictions.", "Build a prediction"),
            ]
            action_cols = st.columns(4)
            for col, (target, description, button_label) in zip(action_cols, action_specs):
                with col:
                    st.markdown(
                        f'<div class="feature-card"><div class="feature-icon">✦</div>'
                        f'<div class="feature-title">{target}</div>'
                        f'<div class="feature-copy">{description}</div></div>',
                        unsafe_allow_html=True
                    )
                    if st.button(button_label, key=f"home_go_{target}", use_container_width=True):
                        st.session_state["pending_workspace"] = target
                        st.rerun()

            st.markdown("### Dataset snapshot")
            left, right = st.columns([1.35, 1])
            with left:
                st.markdown("#### Preview")
                st.dataframe(analysis_df.head(8), use_container_width=True, height=290)
            with right:
                st.markdown("#### Data health")
                health = pd.DataFrame({
                    "Check": ["Complete cells", "Missing cells", "Duplicate rows"],
                    "Count": [int(analysis_df.notna().sum().sum()),
                              int(analysis_df.isna().sum().sum()),
                              int(analysis_df.duplicated().sum())]
                })
                st.dataframe(health, use_container_width=True, hide_index=True)
                if numeric_cols:
                    selected_metric = st.selectbox("Quick metric", numeric_cols, key="home_quick_metric")
                    st.metric(f"Total {selected_metric}", f"{analysis_df[selected_metric].sum():,.2f}")

        # TAB 1: DATASET OVERVIEW
        if page == "Explore Data":

            c1, c2, c3 = st.columns(3)

            c1.metric("Rows", profile["rows"])
            c2.metric("Columns", profile["columns"])
            c3.metric("Duplicates", profile["duplicates"])

            st.subheader("Dataset Preview")
            st.dataframe(df.head(10), use_container_width=True)

            st.subheader("Column Information")

            column_info = pd.DataFrame({
                "Column": df.columns,
                "Data Type": df.dtypes.astype(str).values,
                "Missing Values": df.isnull().sum().values,
                "Missing %": (
                    df.isnull().mean().values * 100
                ).round(2)
            })

            st.dataframe(
                column_info,
                use_container_width=True
            )

            st.subheader("Statistical Summary")
            st.dataframe(
                profile["summary"],
                use_container_width=True
            )

        # TAB 2: DATA CLEANING
        if page == "Explore Data":

            st.subheader("Automated Data Cleaning")

            strategy = st.selectbox(
                "Missing value strategy",
                ["mean", "median", "mode", "drop"]
            )

            remove_duplicates = st.checkbox(
                "Remove duplicate rows",
                value=True
            )

            if st.button("Clean Dataset"):

                cleaned_df, removed_rows = clean_data(
                    df,
                    missing_strategy=strategy,
                    remove_duplicates=remove_duplicates
                )

                st.session_state["cleaned_df"] = cleaned_df

                st.success("Data cleaning completed!")

                st.metric(
                    "Rows removed",
                    removed_rows
                )

                st.dataframe(
                    cleaned_df.head(10),
                    use_container_width=True
                )

                csv = cleaned_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "Download Cleaned CSV",
                    data=csv,
                    file_name="cleaned_dataset.csv",
                    mime="text/csv"
                )

        # USE CLEANED DATA WHEN AVAILABLE
        analysis_df = st.session_state.get("cleaned_df", df)

        # TAB 3: VISUALIZATION
        if page == "Visualize":

            st.subheader("Interactive Data Visualization")

            chart_type = st.selectbox(
                "Select Chart",
                [
                    "Bar Chart",
                    "Line Chart",
                    "Scatter Plot",
                    "Histogram",
                    "Box Plot",
                    "Pie Chart"
                ]
            )

            x_column = st.selectbox(
                "Select X-axis / Category",
                analysis_df.columns
            )

            y_column = None

            if chart_type not in ["Histogram", "Pie Chart"]:

                y_column = st.selectbox(
                    "Select Y-axis",
                    analysis_df.columns
                )

            if st.button("Generate Chart"):

                try:
                    fig = create_chart(
                        analysis_df,
                        chart_type,
                        x_column,
                        y_column
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                except Exception as e:
                    st.error(f"Chart error: {e}")

        # TAB 4: AI INSIGHTS
        if page == "Ask AI":

            st.subheader("AI-Powered Dataset Analysis")

            if st.button("Generate AI Insights"):

                with st.spinner(
                    "Ollama is analyzing your dataset..."
                ):

                    try:
                        summary = analysis_df.describe(
                            include="all"
                        ).to_string()

                        dataset_info = f"""
                        Rows: {len(analysis_df)}
                        Columns: {len(analysis_df.columns)}
                        Column names: {list(analysis_df.columns)}

                        Data types:
                        {analysis_df.dtypes.to_string()}

                        Missing values:
                        {analysis_df.isnull().sum().to_string()}

                        Statistical summary:
                        {summary}

                        Sample records:
                        {analysis_df.head(5).to_string()}
                        """

                        insights = generate_insights(
                            dataset_info
                        )

                        st.markdown(insights)

                    except Exception as e:
                        st.error(f"Ollama error: {e}")

        # TAB 5: NATURAL LANGUAGE QUERYING
        if page == "Ask AI":

            st.subheader("Ask Questions About Your Dataset")

            question = st.text_input(
                "Ask a question",
                placeholder="Which product has the highest sales?"
            )

            if st.button("Analyze Question"):

                if not question.strip():

                    st.warning("Please enter a question.")

                else:

                    with st.spinner(
                        "AI is analyzing your question..."
                    ):

                        try:
                            query_plan = generate_query_plan(
                                analysis_df,
                                question
                            )

                            validate_query_plan(
                                analysis_df,
                                query_plan
                            )

                            result = execute_query(
                                analysis_df,
                                query_plan
                            )

                            st.subheader("Calculated Result")
                            st.write(result)

                            explanation = explain_result(
                                question,
                                result
                            )

                            st.subheader("AI Explanation")
                            st.markdown(explanation)

                        except Exception as e:
                            st.error(f"Query error: {e}")

        # TAB 6: AUTOMATIC DASHBOARD GENERATOR

        if page == "Visualize":

            st.subheader("AI-Powered Dashboard Generator")

            numeric_columns, categorical_columns, date_columns = (
                detect_columns(analysis_df)
            )

            if not numeric_columns:

                st.warning(
                    "No numerical columns found. "
                    "Dashboard generation requires numerical data."
                )

            else:

                st.write(
                    "Automatically generated KPIs and visualizations "
                    "based on your dataset."
                )

                # KPI GENERATION
                kpis = generate_kpis(
                    analysis_df,
                    numeric_columns
                )

                st.subheader("Key Performance Indicators")

                kpi_columns = st.columns(len(kpis))

                for i, kpi in enumerate(kpis):
                    value = kpi["value"]

                    kpi_columns[i].metric(
                        kpi["name"],
                        f"{value:,.2f}"
                    )

                # OPTIONAL CATEGORY FILTER
                if categorical_columns:

                    filter_column = st.selectbox(
                        "Filter dashboard by category",
                        ["None"] + categorical_columns
                    )

                    dashboard_df = analysis_df.copy()

                    if filter_column != "None":
                        values = dashboard_df[
                            filter_column
                        ].dropna().unique().tolist()

                        selected_values = st.multiselect(
                            f"Select {filter_column}",
                            values,
                            default=values
                        )

                        dashboard_df = dashboard_df[
                            dashboard_df[filter_column].isin(
                                selected_values
                            )
                        ]

                else:

                    dashboard_df = analysis_df.copy()

                # REFRESH KPIs AFTER FILTERING
                filtered_kpis = generate_kpis(
                    dashboard_df,
                    numeric_columns
                )

                st.subheader("Filtered KPIs")

                filtered_columns = st.columns(
                    len(filtered_kpis)
                )

                for i, kpi in enumerate(filtered_kpis):
                    filtered_columns[i].metric(
                        kpi["name"],
                        f"{kpi['value']:,.2f}"
                    )

                # CHART GENERATION
                st.subheader("Automatically Generated Charts")

                charts = generate_charts(dashboard_df)

                if charts:

                    for i, fig in enumerate(charts):
                        st.plotly_chart(
                            fig,
                            use_container_width=True,
                            key=f"dashboard_chart_{i}"
                        )

                else:

                    st.info(
                        "Not enough suitable columns "
                        "to generate visualizations."
                    )

        # TAB 7: ADVANCED STATISTICAL ANALYSIS

        if page == "Explore Data":

            st.subheader("Advanced Statistical Analysis")

            numeric_columns = analysis_df.select_dtypes(
                include="number"
            ).columns.tolist()

            # DESCRIPTIVE STATISTICS
            st.subheader("1. Descriptive Statistics")

            summary = get_statistical_summary(analysis_df)

            if not summary.empty:
                st.dataframe(summary, use_container_width=True)
            else:
                st.info("No numerical columns available.")

            # CORRELATION ANALYSIS
            st.divider()
            st.subheader("2. Correlation Analysis")

            correlation = get_correlation_matrix(analysis_df)

            if not correlation.empty:

                import plotly.express as px

                fig = px.imshow(
                    correlation,
                    text_auto=".2f",
                    aspect="auto",
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    title="Feature Correlation Matrix"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("At least two numerical columns are required.")

            # OUTLIER DETECTION
            st.divider()
            st.subheader("3. Outlier Detection")

            if numeric_columns:

                selected_column = st.selectbox(
                    "Select numerical column",
                    numeric_columns,
                    key="outlier_column"
                )

                method = st.selectbox(
                    "Detection method",
                    ["IQR", "Z-score"]
                )

                if st.button("Detect Outliers"):

                    outliers, lower, upper = detect_outliers(
                        analysis_df,
                        selected_column,
                        method
                    )

                    st.metric(
                        "Detected Outliers",
                        len(outliers)
                    )

                    if lower is not None:
                        st.write(
                            f"Lower boundary: {lower:.2f}"
                        )

                        st.write(
                            f"Upper boundary: {upper:.2f}"
                        )

                    if not outliers.empty:

                        st.dataframe(
                            outliers,
                            use_container_width=True
                        )

                    else:
                        st.success("No outliers detected.")

            else:
                st.info("No numerical columns available.")

            # DISTRIBUTION ANALYSIS
            st.divider()
            st.subheader("4. Distribution Analysis")

            if numeric_columns:
                distribution_column = st.selectbox(
                    "Select column for distribution",
                    numeric_columns,
                    key="distribution_column"
                )

                fig = px.histogram(
                    analysis_df,
                    x=distribution_column,
                    marginal="box",
                    title=f"Distribution of {distribution_column}"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # MONTHLY TREND ANALYSIS
            st.divider()
            st.subheader("5. Monthly Trend Analysis")

            date_columns = []

            for column in analysis_df.columns:

                if (
                        pd.api.types.is_datetime64_any_dtype(
                            analysis_df[column]
                        )
                        or "date" in column.lower()
                        or "time" in column.lower()
                ):

                    converted = pd.to_datetime(
                        analysis_df[column],
                        errors="coerce"
                    )

                    if converted.notna().mean() >= 0.8:
                        date_columns.append(column)

            if date_columns and numeric_columns:

                date_column = st.selectbox(
                    "Select date column",
                    date_columns
                )

                metric_column = st.selectbox(
                    "Select metric",
                    numeric_columns
                )

                trend = get_monthly_trend(
                    analysis_df,
                    date_column,
                    metric_column
                )

                if not trend.empty:

                    fig = px.line(
                        trend,
                        x="Month",
                        y=metric_column,
                        markers=True,
                        title=f"Monthly {metric_column} Trend"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.dataframe(
                        trend,
                        use_container_width=True
                    )

                else:
                    st.info("No valid monthly trend data found.")

            else:
                st.info(
                    "A valid date column and numerical column "
                    "are required for trend analysis."
                )

        if page == "Predict":
            st.subheader("Predictive Analytics")

            numeric_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            if len(numeric_columns) < 2:
                st.warning("At least two numerical columns are required.")
            else:
                target_column = st.selectbox(
                    "Select the column to predict",
                    numeric_columns,
                    index=numeric_columns.index("Profit_INR")
                    if "Profit_INR" in numeric_columns else 0
                )

                available_features = [
                    col for col in df.columns
                    if col != target_column
                       and col != "Order_ID"
                       and col != "Customer_ID"
                ]

                feature_columns = st.multiselect(
                    "Select input features",
                    available_features,
                    default=[
                        col for col in [
                            "Quantity",
                            "Unit_Price_INR",
                            "Discount_Rate",
                            "Region",
                            "Category",
                            "Segment"
                        ]
                        if col in available_features
                    ]
                )

                model_name = st.selectbox(
                    "Choose prediction algorithm",
                    ["Random Forest", "Linear Regression"]
                )

                test_size = st.slider(
                    "Testing data percentage",
                    min_value=10,
                    max_value=40,
                    value=20
                )

                if st.button("Train Prediction Model"):
                    if not feature_columns:
                        st.warning("Select at least one input feature.")
                    else:
                        try:
                            model, results, metrics = train_prediction_model(
                                df=df,
                                target_column=target_column,
                                feature_columns=feature_columns,
                                model_name=model_name,
                                test_size=test_size / 100
                            )

                            st.success("Model trained successfully!")

                            st.subheader("Model Performance")

                            col1, col2, col3 = st.columns(3)

                            col1.metric("MAE", f"{metrics['MAE']:,.2f}")
                            col2.metric("RMSE", f"{metrics['RMSE']:,.2f}")
                            col3.metric("R² Score", f"{metrics['R2 Score']:.3f}")

                            st.subheader("Actual vs Predicted")

                            import plotly.express as px

                            fig = px.scatter(
                                results,
                                x="Actual",
                                y="Predicted",
                                title="Actual Values vs Predicted Values",
                                trendline="ols"
                            )

                            st.plotly_chart(fig, use_container_width=True)

                            st.subheader("Prediction Results")

                            st.dataframe(results, use_container_width=True)

                            csv = results.to_csv(index=False).encode("utf-8")

                            st.download_button(
                                "Download Predictions",
                                data=csv,
                                file_name="prediction_results.csv",
                                mime="text/csv"
                            )

                        except Exception as e:
                            st.error(f"Prediction error: {e}")

        if page == "Visualize":
            st.subheader("AI-Powered Dashboard Builder")

            st.write(
                "Describe your business objective. "
                "AI will recommend KPIs and visualizations."
            )

            business_goal = st.text_area(
                "What do you want to understand from this dataset?",
                placeholder=(
                    "Example: Analyze sales performance, "
                    "identify profitable regions and understand product trends."
                )
            )

            if st.button("Generate AI Dashboard"):
                if not business_goal.strip():
                    st.warning("Please enter a business objective.")

                else:
                    try:
                        with st.spinner("AI is analyzing your dataset..."):
                            plan = generate_dashboard_plan(
                                df,
                                business_goal
                            )

                        st.session_state["ai_dashboard_plan"] = plan
                        st.success("AI dashboard generated!")

                    except Exception as e:
                        st.error(f"Dashboard generation failed: {e}")

            plan = st.session_state.get("ai_dashboard_plan")

            if plan:
                st.title(plan["dashboard_title"])

                st.subheader("Recommended KPIs")

                kpis = plan["kpis"]

                if kpis:
                    columns = st.columns(len(kpis))

                    for i, kpi in enumerate(kpis):
                        column = kpi["column"]
                        aggregation = kpi["aggregation"]

                        if aggregation == "sum":
                            value = df[column].sum()
                        else:
                            value = df[column].mean()

                        columns[i].metric(
                            kpi["label"],
                            f"{value:,.2f}"
                        )

                st.divider()
                st.subheader("AI-Recommended Visualizations")

                charts = plan["charts"]

                for i in range(0, len(charts), 2):
                    chart_columns = st.columns(2)

                    for j, chart in enumerate(charts[i:i + 2]):
                        chart_type = chart["type"]
                        x = chart["x"]
                        y = chart.get("y")
                        title = chart.get("title", "AI Recommended Chart")

                        if chart_type == "histogram":
                            fig = px.histogram(
                                df,
                                x=x,
                                title=title
                            )

                        elif chart_type == "scatter":
                            fig = px.scatter(
                                df,
                                x=x,
                                y=y,
                                title=title
                            )

                        elif chart_type in ["bar", "line"]:
                            aggregation = chart.get("aggregation", "sum")

                            grouped = df.groupby(
                                x,
                                dropna=True
                            )[y].agg(aggregation).reset_index()

                            if chart_type == "bar":
                                fig = px.bar(
                                    grouped,
                                    x=x,
                                    y=y,
                                    title=title
                                )
                            else:
                                fig = px.line(
                                    grouped,
                                    x=x,
                                    y=y,
                                    title=title,
                                    markers=True
                                )

                        chart_columns[j].plotly_chart(
                            fig,
                            use_container_width=True
                        )

        if page == "Ask AI":
            st.subheader("AI Data Analyst Agent")

            st.write(
                "Ask a business or data-related question. "
                "The AI agent will decide which analytical tool to use."
            )

            agent_question = st.text_area(
                "Ask your AI Data Analyst",
                placeholder=(
                    "Example: Find the region with the highest total revenue."
                ),
                key="agent_question"
            )

            if st.button("Run AI Agent"):

                if not agent_question.strip():
                    st.warning("Please enter a question.")

                else:
                    try:
                        with st.spinner(
                                "AI agent is thinking and analyzing your data..."
                        ):
                            analysis_df = st.session_state.get(
                                "cleaned_df", df
                            )

                            agent_output = run_data_analyst_agent(
                                analysis_df,
                                agent_question
                            )

                            st.session_state["agent_output"] = agent_output

                    except Exception as e:
                        st.error(f"Agent error: {e}")

            agent_output = st.session_state.get("agent_output")

            if agent_output:

                st.divider()

                st.subheader("Agent Decision")

                st.write(
                    f"**Selected action:** {agent_output['action'].title()}"
                )

                st.write(
                    f"**Reason:** {agent_output['reason']}"
                )

                st.divider()

                st.subheader("Analysis Results")

                action = agent_output["action"]
                result = agent_output["result"]

                if action == "query":

                    st.write(agent_output["explanation"])

                    if isinstance(result, pd.DataFrame):
                        st.dataframe(
                            result,
                            use_container_width=True
                        )
                    else:
                        st.write(result)

                elif action == "insights":

                    st.write(agent_output["explanation"])

                elif action == "statistics":

                    st.markdown("### Descriptive Statistics")

                    if not result["summary"].empty:
                        st.dataframe(
                            result["summary"],
                            use_container_width=True
                        )
                    else:
                        st.info("No numerical columns available.")

                    st.markdown("### Correlation Matrix")

                    if not result["correlation"].empty:
                        fig = px.imshow(
                            result["correlation"],
                            text_auto=".2f",
                            aspect="auto",
                            title="Feature Correlations"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )
                    else:
                        st.info(
                            "At least two numerical columns are required."
                        )

                elif action == "dashboard":

                    st.markdown(
                        f"### {result['dashboard_title']}"
                    )

                    kpis = result["kpis"]

                    if kpis:
                        columns = st.columns(len(kpis))

                        for i, kpi in enumerate(kpis):

                            column = kpi["column"]

                            if kpi["aggregation"] == "sum":
                                value = analysis_df[column].sum()
                            else:
                                value = analysis_df[column].mean()

                            columns[i].metric(
                                kpi["label"],
                                f"{value:,.2f}"
                            )

                    for chart in result["charts"]:

                        chart_type = chart["type"]
                        x = chart["x"]
                        y = chart.get("y")
                        title = chart.get("title", "AI Chart")

                        if chart_type == "histogram":

                            fig = px.histogram(
                                analysis_df,
                                x=x,
                                title=title
                            )

                        elif chart_type == "scatter":

                            fig = px.scatter(
                                analysis_df,
                                x=x,
                                y=y,
                                title=title
                            )

                        else:

                            aggregation = chart.get(
                                "aggregation", "sum"
                            )

                            grouped = analysis_df.groupby(
                                x,
                                dropna=True
                            )[y].agg(aggregation).reset_index()

                            if chart_type == "bar":
                                fig = px.bar(
                                    grouped,
                                    x=x,
                                    y=y,
                                    title=title
                                )
                            else:
                                fig = px.line(
                                    grouped,
                                    x=x,
                                    y=y,
                                    title=title,
                                    markers=True
                                )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                st.success("Agent workflow completed.")

        if page == "Reports":
            st.subheader("Automated Business Report Generator")

            business_goal = st.text_area(
                "Describe the purpose of your business report",
                placeholder=(
                    "Analyze retail sales, identify profitable regions, "
                    "evaluate product performance and summarize business trends."
                ),
                key="report_business_goal"
            )

            if st.button("Generate Business Report"):

                if not business_goal.strip():
                    st.warning("Please enter a business objective.")

                else:
                    try:
                        with st.spinner(
                                "AI is analyzing your dataset and preparing the report..."
                        ):

                            report_df = st.session_state.get(
                                "cleaned_df", df
                            )

                            dataset_summary = f"""
                            Business objective: {business_goal}

                            Dataset shape: {report_df.shape}

                            Column information:
                            {report_df.dtypes.to_string()}

                            Missing values:
                            {report_df.isna().sum().to_string()}

                            Duplicate rows:
                            {report_df.duplicated().sum()}

                            Statistical summary:
                            {report_df.describe(include="all").to_string()}

                            Sample records:
                            {report_df.head(5).to_string()}
                            """

                            ai_summary = generate_insights(
                                dataset_summary
                            )

                            pdf_bytes = create_business_report(
                                report_df,
                                business_goal,
                                ai_summary
                            )

                            st.session_state["business_report_pdf"] = pdf_bytes

                        st.success("Your business report is ready!")

                    except Exception as e:
                        st.error(f"Report generation failed: {e}")

            if st.session_state.get("business_report_pdf"):
                st.download_button(
                    label="Download Business Report (PDF)",
                    data=st.session_state["business_report_pdf"],
                    file_name="AI_Business_Analysis_Report.pdf",
                    mime="application/pdf"
                )


    except Exception as e:
        st.error(f"Application error: {e}")

else:
    if page == "Home":
        st.markdown("""
        <div class="home-hero landing-hero">
            <div class="eyebrow">AI-POWERED ANALYTICS PLATFORM</div>
            <h1>Make your data<br><span>work for you.</span></h1>
            <p>Upload a dataset and move from raw spreadsheets to clear insights, interactive dashboards and smarter decisions.</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="upload-panel">
            <div class="upload-panel-title">Start with your data</div>
            <div class="upload-panel-copy">Upload a CSV or Excel file, or explore the workspace with our sample retail dataset.</div>
        </div>
        """, unsafe_allow_html=True)
        home_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx", "xls"],
                                     key="home_dataset_uploader", label_visibility="collapsed")
        start_cols = st.columns([1, 1, 2])
        with start_cols[0]:
            if st.button("Explore sample data", type="primary", use_container_width=True, key="home_sample_start"):
                st.session_state["demo_mode"] = True
                st.rerun()
        with start_cols[1]:
            if st.button("Open data explorer", use_container_width=True, key="home_explore_start"):
                st.session_state["pending_workspace"] = "Explore Data"
                st.rerun()
        if home_file is not None:
            st.rerun()

        st.markdown("### Everything you need in one workspace")
        feature_specs = [
            ("01", "Explore & clean", "Understand data quality, inspect columns, handle missing values and remove duplicates."),
            ("02", "Visualize", "Create charts and generate dashboards with key performance indicators."),
            ("03", "Ask AI", "Use natural language to ask questions and generate business insights."),
            ("04", "Predict", "Train machine-learning models and compare actual versus predicted values."),
            ("05", "Business reports", "Generate downloadable PDF reports from your dataset."),
            ("06", "Statistical analysis", "Study correlations, distributions, outliers and monthly trends."),
        ]
        feature_grid = st.columns(3)
        for i, (number, title, description) in enumerate(feature_specs):
            with feature_grid[i % 3]:
                st.markdown(
                    f'<div class="feature-card landing-card"><div class="feature-number">{number}</div>'
                    f'<div class="feature-title">{title}</div><div class="feature-copy">{description}</div></div>',
                    unsafe_allow_html=True
                )
    else:
        st.info("Upload a dataset from the sidebar or return to Home to get started.")

