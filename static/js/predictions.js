document.addEventListener(
    "DOMContentLoaded",
    function () {

        const dataElement = document.getElementById(
            "predictionData"
        );

        const canvas = document.getElementById(
            "forecastChart"
        );

        if (!dataElement || !canvas) {

            return;

        }

        if (typeof Chart === "undefined") {

            document.getElementById(
                "predictionChartError"
            ).hidden = false;

            return;

        }

        const result = JSON.parse(
            dataElement.textContent
        );

        const selectedIndex = result.month - 1;

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;


        new Chart(canvas, {

            type: "line",

            data: {

                labels: result.monthly_labels,

                datasets: [{

                    label: "Simulated Demand Units",

                    data: result.monthly_values,

                    borderColor: "#7c3aed",

                    backgroundColor:
                        "rgba(124, 58, 237, 0.12)",

                    borderWidth: 3,

                    fill: true,

                    tension: 0.3,

                    pointRadius: result.monthly_values.map(

                        (_, index) =>

                            index === selectedIndex ? 8 : 4

                    ),

                    pointBackgroundColor:
                        result.monthly_values.map(

                            (_, index) =>

                                index === selectedIndex
                                    ? "#dc2626"
                                    : "#7c3aed"

                        ),

                    pointHoverRadius: 9

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                animation: reducedMotion
                    ? false
                    : { duration: 700 },

                plugins: {

                    legend: {

                        position: "top"

                    },

                    tooltip: {

                        callbacks: {

                            label: function (context) {

                                return (

                                    "Predicted demo units: " +

                                    context.raw

                                );

                            }

                        }

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        suggestedMax: 1,

                        title: {

                            display: true,

                            text: "Synthetic Demand Units"

                        },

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

    }
);