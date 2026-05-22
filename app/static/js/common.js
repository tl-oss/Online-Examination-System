$(function() {
    $('[data-bs-toggle="tooltip"]').tooltip();
    $('[data-bs-toggle="popover"]').popover();
    
    $('.alert').delay(3000).fadeOut('slow');
    
    $('.confirm-delete').on('click', function(e) {
        e.preventDefault();
        var url = $(this).data('url');
        var message = $(this).data('message') || '确定要删除吗？';
        
        if (confirm(message)) {
            $.post(url, function(result) {
                if (result.success) {
                    toastr.success(result.message);
                    setTimeout(function() {
                        location.reload();
                    }, 1000);
                } else {
                    toastr.error(result.message);
                }
            }).fail(function() {
                toastr.error('操作失败，请重试');
            });
        }
    });
    
    $('form').on('submit', function() {
        var $btn = $(this).find('button[type="submit"]');
        $btn.prop('disabled', true).html('<span class="spinner-border spinner-border-sm me-2"></span>处理中...');
    });
    
    toastr.options = {
        "closeButton": true,
        "progressBar": true,
        "positionClass": "toast-top-right",
        "timeOut": "3000"
    };
});

function showToast(message, type = 'success') {
    toastr[type](message);
}

function formatTime(seconds) {
    var hours = Math.floor(seconds / 3600);
    var minutes = Math.floor((seconds % 3600) / 60);
    var secs = seconds % 60;
    
    if (hours > 0) {
        return hours.toString().padStart(2, '0') + ':' + 
               minutes.toString().padStart(2, '0') + ':' + 
               secs.toString().padStart(2, '0');
    }
    return minutes.toString().padStart(2, '0') + ':' + secs.toString().padStart(2, '0');
}
