document.addEventListener("DOMContentLoaded", function () {

    // Check Chart.js availability

    if (typeof Chart === "undefined") {

        document.getElementById("chartError").hidden = false;

        return;

    }

    // Retrieve analytics data

    const dataElement = document.getElementById(
        "analyticsData"
    );

    const data = JSON.parse(
        dataElement.textContent
    );

    // Chart configuration

    Chart.defaults.font.family =
        "Arial, Helvetica, sans-serif";

    Chart.defaults.color = "#64748b";

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    Chart.defaults.animation = reducedMotion
        ? false
        : { duration: 700 };

    // Color palette

    const colors = {

        red: "#dc2626",

        darkRed: "#991b1b",

        blue: "#2563eb",

        green: "#16a34a",

        orange: "#f59e0b",

        purple: "#7c3aed",

        gray: "#94a3b8",

        pink: "#ec4899",

        cyan: "#0891b2"

    };

    const bloodColors = [

        "#dc2626",

        "#f87171",

        "#2563eb",

        "#60a5fa",

        "#7c3aed",

        "#a78bfa",

        "#16a34a",

        "#4ade80",

        "#94a3b8"

    ];


    // Check whether a dataset contains records

    function hasData(values) {

        return values.some(value => value > 0);

    }


    // Display empty state

    function showEmpty(canvasId, message) {

        const canvas = document.getElementById(
            canvasId
        );

        const container = canvas.parentElement;

        const empty = document.createElement("div");

        empty.className = "chart-empty";

        empty.textContent = message;

        container.replaceChildren(empty);

    }


    // Create bar charts

    function createBarChart(
        canvasId,
        chartData,
        label,
        backgroundColors,
        horizontal = false
    ) {

        if (!hasData(chartData.values)) {

            showEmpty(
                canvasId,
                "No records available for this chart yet."
            );

            return;

        }

        const canvas = document.getElementById(
            canvasId
        );

        new Chart(canvas, {

            type: "bar",

            data: {

                labels: chartData.labels,

                datasets: [{

                    label: label,

                    data: chartData.values,

                    backgroundColor: backgroundColors,

                    borderRadius: 7,

                    borderSkipped: false,

                    maxBarThickness: 55

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                indexAxis: horizontal ? "y" : "x",

                plugins: {

                    legend: {

                        display: false

                    }

                },

                scales: {

                    x: {

                        beginAtZero: horizontal,

                        grid: {

                            display: horizontal

                        },

                        ticks: horizontal
                            ? { precision: 0 }
                            : {}

                    },

                    y: {

                        beginAtZero: !horizontal,

                        grid: {

                            color: "#e2e8f0",

                            display: !horizontal

                        },

                        ticks: horizontal
                            ? {}
                            : { precision: 0 }

                    }

                }

            }

        });

    }


    // Create doughnut charts

    function createDoughnutChart(
        canvasId,
        chartData,
        backgroundColors
    ) {

        if (!hasData(chartData.values)) {

            showEmpty(
                canvasId,
                "No records available for this chart yet."
            );

            return;

        }

        const canvas = document.getElementById(
            canvasId
        );

        new Chart(canvas, {

            type: "doughnut",

            data: {

                labels: chartData.labels,

                datasets: [{

                    data: chartData.values,

                    backgroundColor: backgroundColors,

                    borderColor: "#ffffff",

                    borderWidth: 4,

                    hoverOffset: 8

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "65%",

                plugins: {

                    legend: {

                        position: "bottom",

                        labels: {

                            padding: 20,

                            usePointStyle: true

                        }

                    },

                    tooltip: {

                        callbacks: {

                            label: function (context) {

                                const values =
                                    context.dataset.data;

                                const total = values.reduce(
                                    (sum, value) => sum + value,
                                    0
                                );

                                const percentage = total
                                    ? (
                                        context.raw / total * 100
                                    ).toFixed(1)
                                    : 0;

                                return (
                                    context.label +
                                    ": " +
                                    context.raw +
                                    " (" +
                                    percentage +
                                    "%)"
                                );

                            }

                        }

                    }

                }

            }

        });

    }


    // Chart 1 - Blood group distribution

    createBarChart(

        "bloodGroupChart",

        data.blood_groups,

        "Registered Donors",

        bloodColors

    );


    // Chart 2 - Donor and recipient comparison

    createDoughnutChart(

        "userRoleChart",

        data.user_roles,

        [

            colors.red,

            colors.blue

        ]

    );


    // Chart 3 - Donor availability

    createDoughnutChart(

        "availabilityChart",

        data.availability,

        [

            colors.green,

            colors.gray

        ]

    );


    // Chart 4 - Request status

    createDoughnutChart(

        "requestStatusChart",

        data.request_status,

        [

            colors.orange,

            colors.green,

            colors.gray

        ]

    );


    // Chart 5 - Monthly request trends

    const trendCanvas = document.getElementById(
        "monthlyTrendChart"
    );

    new Chart(trendCanvas, {

        type: "line",

        data: {

            labels: data.monthly_trends.labels,

            datasets: [{

                label: "Blood Requests",

                data: data.monthly_trends.values,

                borderColor: colors.red,

                backgroundColor: "rgba(220, 38, 38, 0.12)",

                borderWidth: 3,

                fill: true,

                tension: 0.35,

                pointRadius: 5,

                pointHoverRadius: 8,

                pointBackgroundColor: colors.red

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                legend: {

                    display: false

                }

            },

            scales: {

                y: {

                    beginAtZero: true,

                    suggestedMax: 1,

                    ticks: {

                        precision: 0

                    },

                    grid: {

                        color: "#e2e8f0"

                    }

                },

                x: {

                    grid: {

                        display: false

                    }

                }

            }

        }

    });


    // Chart 6 - City-wise donor distribution

    createBarChart(

        "cityChart",

        data.cities,

        "Registered Donors",

        colors.blue,

        true

    );


    // Chart 7 - Request urgency

    createDoughnutChart(

        "urgencyChart",

        data.urgency,

        [

            colors.blue,

            colors.orange,

            colors.red

        ]

    );


    // Chart 8 - Requested blood units

    createBarChart(

        "demandChart",

        data.requested_units,

        "Recorded Requested Units",

        bloodColors.slice(0, 8)

    );

});