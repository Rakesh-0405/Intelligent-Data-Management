
// Get quality scores from the HTML page

const completeness = parseFloat(
    document.getElementById("completeness").textContent
);

const validity = parseFloat(
    document.getElementById("validity").textContent
);

const uniqueness = parseFloat(
    document.getElementById("uniqueness").textContent
);

const consistency = parseFloat(
    document.getElementById("consistency").textContent
);

// Get chart element
const chartElement = document.getElementById("qualityChart");

// Create Data Quality Chart
if (chartElement) {

    new Chart(chartElement, {

        type: "bar",

        data: {

            labels: [
                "Completeness",
                "Validity",
                "Uniqueness",
                "Consistency"
            ],

            datasets: [{
                label: "Data Quality Score (%)",

                data: [
                    completeness,
                    validity,
                    uniqueness,
                    consistency
                ],

                backgroundColor: [
                    "#2563eb",
                    "#16a34a",
                    "#9333ea",
                    "#f59e0b"
                ],

                borderRadius: 6,
                barThickness: 45
            }]

        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            scales: {

                y: {
                    beginAtZero: true,
                    max: 100,

                    title: {
                        display: true,
                        text: "Quality Percentage (%)"
                    }
                }

            },

            plugins: {

                legend: {
                    display: true
                },

                title: {
                    display: true,
                    text: "Customer Data Quality Scores"
                }

            }

        }

    });

}
