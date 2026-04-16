// On page load, read URL params and set inputs
$(document).ready(function () {
    const params_1 = new URLSearchParams(window.location.search);
    console.log(params_1)
    $("#category").val(params_1.get("category"));
    $("#author").val(params_1.get("author"));
    $("#genre").val(params_1.get("genre"));
    $("#sort_by").val(params_1.get("sort_by"));
});

$(document).ready(function () {
    console.log("We are inside JQuery ready()");

    // Open LoginModal After Activating Account & After SignUP
    const params = new URLSearchParams(window.location.search);
    if (params.get("showLogin") === "true") {
        $("#loginModal").modal("show");
    }

    //   View Password
    $(".password-toggle").on("click", function () {
        const $input = $(this).siblings("input");
        const $icon = $(this).find("i");

        // Toggle password visibility
        const type = $input.attr("type") === "password" ? "text" : "password";
        $input.attr("type", type);

        // Toggle icon
        $icon.toggleClass("bi-eye bi-eye-slash");
    });

    // Register user
    // $("#signup_btn").click(function (e) {
    $("#signupForm").on("submit", function (e) {
        e.preventDefault();
        e.stopPropagation();

        const formData = {
            first_name: $("#first_name").val().trim(),
            last_name: $("#last_name").val().trim(),
            username: $("#username").val().trim(),
            email: $("#email").val().trim(),
            password: $("#password").val().trim(),
            confirm_password: $("#confirm_password").val().trim(),
            role: $("#role").val(),
            csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val(),
        };

        $.ajax({
            url: "/account/register/",
            method: "POST",
            data: formData,

            beforeSend: function () {
                $("#spinner-overlay").show();
                $("#signup_btn").prop("disabled", true);
            },

            success: function (response) {
                if (response.success) {
                    $("#signup_acknowledge")
                        .stop(true, true)
                        .hide()
                        .html(`<div class="alert alert-success p-3">${response.message}</div>`)
                        .fadeIn();

                    // Reset & Hide SignUp form
                    setTimeout(() => {
                        $("#signupForm")[0].reset();
                        $("#signupModal").modal('hide');

                    }, 5000);

                    // Redirect with flag
                    setTimeout(() => {
                        window.location.href = response.redirect_url + "?showLogin=true";
                    }, 2500);


                }
            },

            error: function (xhr) {
                const errorMsg = xhr.responseJSON?.error || "Something went wrong.";
                $("#signup_acknowledge").hide().html(`<div class="alert alert-danger p-3">${errorMsg}</div>`).fadeIn().delay(5000).fadeOut();
            },

            complete: function () {
                $("#spinner-overlay").hide();
                $("#signup_btn").prop("disabled", false);
            }
        });
    });


    // Login user
    $("#login_form").on("submit", function (e) {
        e.preventDefault();
        e.stopPropagation();

        console.log("🔐 Logging in...");

        $.ajax({
            url: "/account/login/",
            method: "POST",
            data: {
                email: $("#login_email").val().trim(),
                password: $("#login_password").val(),
                next_url: $("#next_url").val(),
                csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val(),
            },
            success: function (response) {
                if (response.success) {
                    console.log('Login Successful');

                    $("#login_acknowledge")
                        .stop(true, true)
                        .hide()
                        .html(`<div class="alert alert-success p-3">${response.message}</div>`)
                        .fadeIn();

                    // Reset & Hide the Login modal
                    setTimeout(() => {
                        $("#login_form")[0].reset();    // Process-1 to hide modal
                        $("#loginModal").modal('hide');  // hide AFTER message
                    }, 2000);

                    // Process-2 to hide modal when using Bootstrap 5 (If not work process-1)
                    // var login_modal = new bootstrap.Modal(document.getElementById('loginModal'));
                    // login_modal.hide();

                    setTimeout(() => {
                        window.location.href = response.redirect_url;
                    }, 2500);
                }
            },
            error: function (xhr) {
                const errorMsg = xhr.responseJSON?.error || "Something went wrong.";
                $("#login_acknowledge").hide().html(`<div class="alert alert-danger p-3">${errorMsg}</div>`).fadeIn().delay(5000).fadeOut();
            },
        });
    });

    // Loader Show and Hide
    function showLoader() {
        document.getElementById("search-spinner-overlay").style.display = "flex";
    }
    function hideLoader() {
        document.getElementById("search-spinner-overlay").style.display = "none";
    }

    // ------------------------------------------------
    //                  Search App                  
    // ------------------------------------------------
    //-------- Search Button Function --------
    $("#search_btn").on("click", function (e) {
        e.preventDefault();

        $.ajax({
            url: "/search/",
            type: "POST",
            data: {
                search_by: $("#search_by").val(),
                model: $("#model").val(),
                search_element: $("#search_element").val().trim(),
                csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()
            },

            beforeSend: function () {
                showLoader();
                // $("#search-spinner-overlay").show();
            },

            success: function (response) {
                $("#book_list_acknowledge").text(response.message)
                    .css("color", "green")
                    .fadeIn().delay(15000).fadeOut();

                $("#display_result").html(response.books)

            },

            error: function (xhr) {
                // This runs when status is 400 or other error codes
                const errorMsg = xhr.responseJSON?.error || "Something went wrong.";
                // print msg in normal text format
                // $("#search_acknowledge").text(errorMsg)
                //     .css("color", "#c3ff00")
                //     .fadeIn().delay(10000).fadeOut();

                // Using Bootstrap Alerts
                $("#search_acknowledge").hide().html(`<div class="alert alert-danger rounded-25 p-3">${errorMsg}</div>`).fadeIn().delay(5000).fadeOut();
            },

            complete: function () {
                hideLoader();
                // $("#search-spinner-overlay").hide();
            }

        });
    });


    // ------------------------------------------------
    //                  Filter App                  
    // ------------------------------------------------

    // ----- Search button function inside Filter App -----
    $("#filter_search_button").on("click", function (e) {
        e.preventDefault();

        $.ajax({
            url: "/filter/search/",
            type: "POST",
            data: {
                search_element: $("#filter_search_element").val().trim(),
                csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()
            },

            success: function (response) {
                $("#heading_text").text(response.heading_text);
                $("#filter_result").html(response.page_obj);
            },

            error: function (xhr) {
                // console.log("responseJSON:", xhr.responseJSON);
                // This runs when status is 400 or other error codes
                const errorMsg = xhr.responseJSON?.error || "Something went wrong.";

                // Using Bootstrap Alerts
                $("#filter_search_acknowledge").hide().html(`<div class="alert alert-danger rounded-25 p-3">${errorMsg}</div>`).fadeIn().delay(5000).fadeOut();
            },
        });
    });
    
    // 1. Direct binding :- $('#stream_id').on('change', function () {
    // The event is attached only to existing elements with ID stream_id.
    // Works only if the element is already in the DOM at the time this code runs.
    // Will NOT work for dynamically added elements
    
    // 2. Event delegation :- $(document).on('change', '#stream_id', function(event){
    // The event is attached to document, not directly to #category.
    // It listens for change events that bubble up from any element matching #category.
    // Works for:
    // Elements that exist now
    // Elements added later dynamically (e.g., via AJAX)
    
    // Update author and genre according to Category
    $(document).on('change', '#category', function(event){
        const category_id = $('#category').val();
        console.log(`Category selected:- ${category_id}`);

        if(!category_id){
            $('#author').html('<option value="">Select Author</option>');
            $('#genre').html('<option value="">Select Genre</option>');
            return;
        }

        $.ajax({
            url: `/filter/get_author_and_genre_by_category/`,
            type: 'GET',
            data: {
                category_id: category_id,
            },
            success: function (response) {
                // Process - 1
                let author_options = $('#author');
                author_options.empty();
                author_options.append(
                    '<option value="" selected>Select Author</option>'
                );
                $.each(response.authors, function (index,author) {
                    author_options.append(
                        `<option value="${author.id}">${author.name}</option>`
                    );
                });

                // process - 2
                let genre_options = '<option value="">Select Genre</option>';
                response.genres.forEach(function (genre) {
                    genre_options += `<option value="${genre.id}">${genre.name}</option>`;
                });

                $('#genre').html(genre_options);

                // Apply selected Author and Genre after dropdown populated
                if (selectedSemester) {
                    sem_dropdown.val(selectedSemester);
                    selectedSemester = null; // reset
                }
            },
            error: function () {
                console.log('Something went wrong')
            }
        });
    });
    
    // Update genre according to Author
    $(document).on('change', '#author', function(event){
        const category_id = $('#category').val();
        const author_id = $('#author').val();
        console.log(`Category selected:- ${author_id}`);

        if(!author_id){
            $('#genre').html('<option value="">Select Genre</option>');
            return;
        }

        $.ajax({
            url: `/filter/get_genre_by_author/`,
            type: 'GET',
            data: {
                category_id: category_id,
                author_id: author_id,
            },
            success: function (response) {
                let genre_options = '<option value="">Select Genre</option>';
                response.genres.forEach(function (genre) {
                    genre_options += `<option value="${genre.id}">${genre.name}</option>`;
                });

                $('#genre').html(genre_options);

                // Apply selected Genre after dropdown populated
                if (selectedSemester) {
                    sem_dropdown.val(selectedSemester);
                    selectedSemester = null; // reset
                }
            },
            error: function () {
                console.log('Something went wrong')
            }
        });
    });

    // ----- Filter button function inside Filter App -----
    // process 1
    $('#filter_button').on("click",function (e) {
        e.preventDefault();
        console.log('Filter Button clicked.')
        $.ajax({
            url: "/filter/",
            type: "GET",
            data: {
                category: $("#category").val(),
                author: $("#author").val(),
                genre: $("#genre").val(),
                sort_by: $("#sort_by").val(),
                csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()
            },

            success: function (response) {
                $("#heading_text").text(response.heading_text);
                $("#filter_result").html(response.page_obj)
                
            },

            error: function (xhr) {
                // console.log("responseJSON:", xhr.responseJSON);
                // This runs when status is 400 or other error codes
                const errorMsg = xhr.responseJSON?.error || "Something went wrong.";

                // Using Bootstrap Alerts
                $("#filter_search_acknowledge").hide().html(`<div class="alert alert-danger rounded-25 p-3">${errorMsg}</div>`).fadeIn().delay(5000).fadeOut();
            },
        });
    });

    // process 2
    // function loadFilteredBooks(page = 1) {
    //     const params = {
    //         category: $("#category").val(),
    //         author: $("#author").val(),
    //         genre: $("#genre").val(),
    //         sort_by: $("#sort_by").val(),
    //         page: page
    //     };

    //     $.ajax({
    //         url: "/filter/",
    //         type: "GET",
    //         data: params,

    //         success: function (response) {
    //             $("#heading_text").text(response.heading_text);
    //             $("#filter_result").html(response.page_obj);

    //             // Update URL (optional but recommended)
    //             const queryString = new URLSearchParams(params).toString();
    //             window.history.pushState(null, "", `?${queryString}`);
    //         },

    //         error: function (xhr) {
    //             const errorMsg = xhr.responseJSON?.error || "Something went wrong.";

    //             $("#filter_search_acknowledge")
    //                 .hide()
    //                 .html(`<div class="alert alert-danger rounded-25 p-3">${errorMsg}</div>`)
    //                 .fadeIn()
    //                 .delay(5000)
    //                 .fadeOut();
    //         },
    //     });
    // }

    // $(document).on("click", ".page-link", function (e) {
    //     e.preventDefault();

    //     const url = new URL($(this).attr("href"), window.location.origin);
    //     const page = url.searchParams.get("page");

    //     console.log("Pagination clicked. Page:", page);

    //     loadFilteredBooks(page);
    // });

});