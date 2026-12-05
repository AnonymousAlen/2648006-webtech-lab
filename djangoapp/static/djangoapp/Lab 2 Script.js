// Talent Connect JavaScript


// 1. Show and hide registration information

const toggleButton = document.getElementById("toggleInfo");

if (toggleButton) {

    toggleButton.addEventListener("click", function() {

        const info =
            document.getElementById("registrationInfo");

        if (info.style.display === "none") {

            info.style.display = "block";

            toggleButton.textContent =
                "Hide Information";

        } else {

            info.style.display = "none";

            toggleButton.textContent =
                "Show Information";
        }

    });

}


// 2. Validate the talent registration form

const talentForm =
    document.getElementById("talentForm");

if (talentForm) {

    talentForm.addEventListener("submit", function(event) {

        const name =
            document.getElementById("name").value.trim();

        const email =
            document.getElementById("email").value.trim();

        const category =
            document.getElementById("category").value;

        // 3. Validate user input

        if (name === "") {

            event.preventDefault();

            alert("Please enter your name.");

            return;
        }

        if (email === "") {

            event.preventDefault();

            alert("Please enter your email.");

            return;
        }

        if (category === "") {

            event.preventDefault();

            alert("Please select a talent category.");

            return;
        }

    });

}


// 4. Search and filter the talent table

const searchBox =
    document.getElementById("talentSearch");

if (searchBox) {

    function filterTalents() {

        const searchText =
            searchBox.value.toLowerCase().trim();

        const rows =
            document.querySelectorAll(
                "#talentTable .talent-row"
            );

        let visibleCount = 0;

        rows.forEach(function(row) {

            const rowText =
                row.textContent.toLowerCase();

            if (rowText.includes(searchText)) {

                row.style.display = "";

                visibleCount++;

            } else {

                row.style.display = "none";

            }

        });

        // Update the talent counter

        const talentCount =
            document.getElementById("talentCount");

        if (talentCount) {

            if (visibleCount === 1) {

                talentCount.textContent =
                    "Showing 1 talent";

            } else {

                talentCount.textContent =
                    "Showing " + visibleCount + " talents";

            }

        }

    }


    // Filter immediately while typing

    searchBox.addEventListener("input", function() {

        filterTalents();

    });


    // Apply saved cookie search when page opens

    if (searchBox.value.trim() !== "") {

        filterTalents();

    }

}