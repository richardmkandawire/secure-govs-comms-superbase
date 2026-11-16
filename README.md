# Secure Digital Communication Platform

**Secure Digital Communication Platform for Public Institutions (SecureGovComms)**

A secure web-based communication platform designed to facilitate confidential messaging, secure file sharing, account management, organizational permissions, and administrative operations within public institutions.

The platform consists of a React frontend and a Django REST Framework backend, supported by a MySQL database and WebSocket services for real-time communication.

## Project Structure

```text
# Project Structure

```
Secure-Digital-Communication-Platform-Backend/
├── backend
│   ├── accounts
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-314.pyc
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   ├── admin_analytics.cpython-314.pyc
│   │   │   ├── admin_analytics.cpython-315.pyc
│   │   │   ├── admin_urls.cpython-314.pyc
│   │   │   ├── admin_urls.cpython-315.pyc
│   │   │   ├── admin_views.cpython-314.pyc
│   │   │   ├── admin_views.cpython-315.pyc
│   │   │   ├── admin.cpython-314.pyc
│   │   │   ├── admin.cpython-315.pyc
│   │   │   ├── apps.cpython-314.pyc
│   │   │   ├── apps.cpython-315.pyc
│   │   │   ├── biometric_views.cpython-315.pyc
│   │   │   ├── email_verification.cpython-314.pyc
│   │   │   ├── email_verification.cpython-315.pyc
│   │   │   ├── encryption_views.cpython-315.pyc
│   │   │   ├── face_views.cpython-314.pyc
│   │   │   ├── face_views.cpython-315.pyc
│   │   │   ├── face.cpython-314.pyc
│   │   │   ├── face.cpython-315.pyc
│   │   │   ├── ip_whitelist_views.cpython-315.pyc
│   │   │   ├── mfa_views.cpython-314.pyc
│   │   │   ├── mfa_views.cpython-315.pyc
│   │   │   ├── mfa.cpython-314.pyc
│   │   │   ├── mfa.cpython-315.pyc
│   │   │   ├── models.cpython-314.pyc
│   │   │   ├── models.cpython-315.pyc
│   │   │   ├── organization_views.cpython-315.pyc
│   │   │   ├── otp_views.cpython-315.pyc
│   │   │   ├── passkey_views.cpython-314.pyc
│   │   │   ├── passkey_views.cpython-315.pyc
│   │   │   ├── password_policy_views.cpython-315.pyc
│   │   │   ├── password_policy.cpython-315.pyc
│   │   │   ├── password_reset_views.cpython-314.pyc
│   │   │   ├── password_reset_views.cpython-315.pyc
│   │   │   ├── permission_views.cpython-315.pyc
│   │   │   ├── permissions.cpython-314.pyc
│   │   │   ├── permissions.cpython-315.pyc
│   │   │   ├── profile_views.cpython-314.pyc
│   │   │   ├── profile_views.cpython-315.pyc
│   │   │   ├── sensitive_mfa_views.cpython-315.pyc
│   │   │   ├── serializers.cpython-314.pyc
│   │   │   ├── serializers.cpython-315.pyc
│   │   │   ├── session_timeout_views.cpython-315.pyc
│   │   │   ├── session_views.cpython-315.pyc
│   │   │   ├── test_email_verification.cpython-314.pyc
│   │   │   ├── test_email_verification.cpython-315.pyc
│   │   │   ├── test_face.cpython-314.pyc
│   │   │   ├── test_face.cpython-315.pyc
│   │   │   ├── test_mfa.cpython-314.pyc
│   │   │   ├── test_mfa.cpython-315.pyc
│   │   │   ├── test_otp_methods.cpython-315.pyc
│   │   │   ├── test_passkeys.cpython-314.pyc
│   │   │   ├── test_passkeys.cpython-315.pyc
│   │   │   ├── test_password_reset.cpython-314.pyc
│   │   │   ├── test_password_reset.cpython-315.pyc
│   │   │   ├── test_profile.cpython-314.pyc
│   │   │   ├── test_profile.cpython-315.pyc
│   │   │   ├── test_registration.cpython-314.pyc
│   │   │   ├── test_registration.cpython-315.pyc
│   │   │   ├── test_tmp_mfa_enforcement.cpython-315.pyc
│   │   │   ├── tests.cpython-314.pyc
│   │   │   ├── tests.cpython-315.pyc
│   │   │   ├── urls.cpython-314.pyc
│   │   │   ├── urls.cpython-315.pyc
│   │   │   ├── views.cpython-314.pyc
│   │   │   └── views.cpython-315.pyc
│   │   ├── management
│   │   │   ├── __pycache__
│   │   │   │   ├── __init__.cpython-314.pyc
│   │   │   │   └── __init__.cpython-315.pyc
│   │   │   ├── commands
│   │   │   │   ├── __pycache__
│   │   │   │   │   ├── __init__.cpython-314.pyc
│   │   │   │   │   ├── __init__.cpython-315.pyc
│   │   │   │   │   ├── face_selftest.cpython-314.pyc
│   │   │   │   │   └── mfa_enroll.cpython-314.pyc
│   │   │   │   ├── __init__.py
│   │   │   │   ├── face_selftest.py
│   │   │   │   └── mfa_enroll.py
│   │   │   └── __init__.py
│   │   ├── migrations
│   │   │   ├── __pycache__
│   │   │   │   ├── __init__.cpython-314.pyc
│   │   │   │   ├── __init__.cpython-315.pyc
│   │   │   │   ├── 0001_initial.cpython-314.pyc
│   │   │   │   ├── 0001_initial.cpython-315.pyc
│   │   │   │   ├── 0002_alter_user_managers.cpython-314.pyc
│   │   │   │   ├── 0002_alter_user_managers.cpython-315.pyc
│   │   │   │   ├── 0002_department_alter_user_department.cpython-314.pyc
│   │   │   │   ├── 0002_permission_rolepermission_userpermission.cpython-315.pyc
│   │   │   │   ├── 0003_alter_department_options_alter_user_managers_and_more.cpython-315.pyc
│   │   │   │   ├── 0003_usersession.cpython-315.pyc
│   │   │   │   ├── 0004_organization_user_organization_organizationmember.cpython-315.pyc
│   │   │   │   ├── 0005_encryptionkey.cpython-315.pyc
│   │   │   │   ├── 0006_ipwhitelist.cpython-315.pyc
│   │   │   │   ├── 0007_user_biometric_timeout_minutes_and_more.cpython-315.pyc
│   │   │   │   ├── 0008_organization_password_history_count_and_more.cpython-315.pyc
│   │   │   │   ├── 0009_organization_enable_idle_timeout_and_more.cpython-315.pyc
│   │   │   │   ├── 0010_user_require_mfa_for_sensitive_actions.cpython-315.pyc
│   │   │   │   ├── 0011_emailotpdevice_smsdevice.cpython-315.pyc
│   │   │   │   ├── 0012_seed_role_permissions.cpython-315.pyc
│   │   │   │   ├── 0013_organization_mfa_enforced_and_more.cpython-315.pyc
│   │   │   │   ├── 0014_emailotpdevice_name_smsdevice_name_and_more.cpython-315.pyc
│   │   │   │   └── 0015_grant_messaging_delete.cpython-315.pyc
│   │   │   ├── __init__.py
│   │   │   ├── 0001_initial.py
│   │   │   ├── 0002_permission_rolepermission_userpermission.py
│   │   │   ├── 0003_usersession.py
│   │   │   ├── 0004_organization_user_organization_organizationmember.py
│   │   │   ├── 0005_encryptionkey.py
│   │   │   ├── 0006_ipwhitelist.py
│   │   │   ├── 0007_user_biometric_timeout_minutes_and_more.py
│   │   │   ├── 0008_organization_password_history_count_and_more.py
│   │   │   ├── 0009_organization_enable_idle_timeout_and_more.py
│   │   │   ├── 0010_user_require_mfa_for_sensitive_actions.py
│   │   │   ├── 0011_emailotpdevice_smsdevice.py
│   │   │   ├── 0012_seed_role_permissions.py
│   │   │   ├── 0013_organization_mfa_enforced_and_more.py
│   │   │   ├── 0014_emailotpdevice_name_smsdevice_name_and_more.py
│   │   │   └── 0015_grant_messaging_delete.py
│   │   ├── __init__.py
│   │   ├── admin_analytics.py
│   │   ├── admin_urls.py
│   │   ├── admin_views.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── biometric_views.py
│   │   ├── email_verification.py
│   │   ├── encryption_views.py
│   │   ├── face_views.py
│   │   ├── face.py
│   │   ├── ip_whitelist_views.py
│   │   ├── mfa_views.py
│   │   ├── mfa.py
│   │   ├── models.py
│   │   ├── organization_views.py
│   │   ├── otp_views.py
│   │   ├── passkey_views.py
│   │   ├── password_policy_views.py
│   │   ├── password_policy.py
│   │   ├── password_reset_views.py
│   │   ├── permission_views.py
│   │   ├── permissions.py
│   │   ├── profile_views.py
│   │   ├── sensitive_mfa_views.py
│   │   ├── serializers.py
│   │   ├── session_timeout_views.py
│   │   ├── session_views.py
│   │   ├── test_admin.api.py
│   │   ├── test_email_verification.py
│   │   ├── test_face.py
│   │   ├── test_mfa.py
│   │   ├── test_otp_methods.py
│   │   ├── test_passkeys.py
│   │   ├── test_password_reset.py
│   │   ├── test_profile.py
│   │   ├── test_registration.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── audit
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-314.pyc
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   ├── admin.cpython-314.pyc
│   │   │   ├── admin.cpython-315.pyc
│   │   │   ├── analytics_views.cpython-315.pyc
│   │   │   ├── apps.cpython-314.pyc
│   │   │   ├── apps.cpython-315.pyc
│   │   │   ├── models.cpython-314.pyc
│   │   │   ├── models.cpython-315.pyc
│   │   │   ├── security_views.cpython-315.pyc
│   │   │   ├── tests.cpython-315.pyc
│   │   │   ├── urls.cpython-315.pyc
│   │   │   ├── utils.cpython-314.pyc
│   │   │   ├── utils.cpython-315.pyc
│   │   │   └── views.cpython-315.pyc
│   │   ├── migrations
│   │   │   ├── __pycache__
│   │   │   │   ├── __init__.cpython-314.pyc
│   │   │   │   ├── __init__.cpython-315.pyc
│   │   │   │   ├── 0001_initial.cpython-314.pyc
│   │   │   │   ├── 0001_initial.cpython-315.pyc
│   │   │   │   ├── 0002_remove_auditlog_user_agent_alter_auditlog_action_and_more.cpython-315.pyc
│   │   │   │   ├── 0002_securityalert_loginattempt.cpython-315.pyc
│   │   │   │   ├── 0003_usagemetric.cpython-315.pyc
│   │   │   │   └── 0004_alter_auditlog_table.cpython-315.pyc
│   │   │   ├── __init__.py
│   │   │   ├── 0001_initial.py
│   │   │   ├── 0002_securityalert_loginattempt.py
│   │   │   ├── 0003_usagemetric.py
│   │   │   └── 0004_alter_auditlog_table.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── analytics_views.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── security_views.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   ├── utils.py
│   │   └── views.py
│   ├── config
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-314.pyc
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   ├── asgi.cpython-314.pyc
│   │   │   ├── asgi.cpython-315.pyc
│   │   │   ├── settings_test_sqlite.cpython-315.pyc
│   │   │   ├── settings.cpython-314.pyc
│   │   │   ├── settings.cpython-315.pyc
│   │   │   ├── urls.cpython-314.pyc
│   │   │   ├── urls.cpython-315.pyc
│   │   │   └── wsgi.cpython-315.pyc
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── face_models
│   │   ├── face_detection_yunet_2023mar.onnx
│   │   └── face_recognition_sface_2021dec.onnx
│   ├── files
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   ├── admin.cpython-315.pyc
│   │   │   ├── apps.cpython-315.pyc
│   │   │   ├── models.cpython-315.pyc
│   │   │   ├── scanning.cpython-315.pyc
│   │   │   ├── serializers.cpython-315.pyc
│   │   │   ├── signing.cpython-315.pyc
│   │   │   ├── tests.cpython-315.pyc
│   │   │   ├── urls.cpython-315.pyc
│   │   │   └── views.cpython-315.pyc
│   │   ├── migrations
│   │   │   ├── __pycache__
│   │   │   │   ├── __init__.cpython-315.pyc
│   │   │   │   ├── 0001_initial.cpython-315.pyc
│   │   │   │   └── 0002_sharedfile_current_version_sharedfile_scan_detail_and_more.cpython-315.pyc
│   │   │   ├── __init__.py
│   │   │   ├── 0001_initial.py
│   │   │   └── 0002_sharedfile_current_version_sharedfile_scan_detail_and_more.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── scanning.py
│   │   ├── serializers.py
│   │   ├── signing.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── Lib
│   │   └── site-packages
│   │       ├── _argon2_cffi_bindings
│   │       │   ├── __pycache__
│   │       │   │   └── __init__.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   └── _ffi.pyd
│   │       ├── argon2
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── __main__.cpython-314.pyc
│   │       │   │   ├── _legacy.cpython-314.pyc
│   │       │   │   ├── _password_hasher.cpython-314.pyc
│   │       │   │   ├── _utils.cpython-314.pyc
│   │       │   │   ├── exceptions.cpython-314.pyc
│   │       │   │   ├── low_level.cpython-314.pyc
│   │       │   │   └── profiles.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   ├── __main__.py
│   │       │   ├── _legacy.py
│   │       │   ├── _password_hasher.py
│   │       │   ├── _utils.py
│   │       │   ├── exceptions.py
│   │       │   ├── low_level.py
│   │       │   ├── profiles.py
│   │       │   └── py.typed
│   │       ├── argon2_cffi_bindings-26.1.0.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   └── WHEEL
│   │       ├── argon2_cffi-25.1.0.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   └── WHEEL
│   │       ├── asgiref
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── compatibility.cpython-314.pyc
│   │       │   │   ├── current_thread_executor.cpython-314.pyc
│   │       │   │   ├── local.cpython-314.pyc
│   │       │   │   ├── server.cpython-314.pyc
│   │       │   │   ├── sync.cpython-314.pyc
│   │       │   │   ├── testing.cpython-314.pyc
│   │       │   │   ├── timeout.cpython-314.pyc
│   │       │   │   ├── typing.cpython-314.pyc
│   │       │   │   └── wsgi.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   ├── compatibility.py
│   │       │   ├── current_thread_executor.py
│   │       │   ├── local.py
│   │       │   ├── py.typed
│   │       │   ├── server.py
│   │       │   ├── sync.py
│   │       │   ├── testing.py
│   │       │   ├── timeout.py
│   │       │   ├── typing.py
│   │       │   └── wsgi.py
│   │       ├── asgiref-3.12.1.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── axes
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── admin.cpython-314.pyc
│   │       │   │   ├── apps.cpython-314.pyc
│   │       │   │   ├── attempts.cpython-314.pyc
│   │       │   │   ├── backends.cpython-314.pyc
│   │       │   │   ├── checks.cpython-314.pyc
│   │       │   │   ├── conf.cpython-314.pyc
│   │       │   │   ├── decorators.cpython-314.pyc
│   │       │   │   ├── exceptions.cpython-314.pyc
│   │       │   │   ├── helpers.cpython-314.pyc
│   │       │   │   ├── middleware.cpython-314.pyc
│   │       │   │   ├── models.cpython-314.pyc
│   │       │   │   ├── signals.cpython-314.pyc
│   │       │   │   └── utils.cpython-314.pyc
│   │       │   ├── handlers
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── base.py
│   │       │   │   ├── cache.py
│   │       │   │   ├── database.py
│   │       │   │   ├── dummy.py
│   │       │   │   ├── proxy.py
│   │       │   │   └── test.py
│   │       │   ├── locale
│   │       │   │   ├── ar
│   │       │   │   ├── de
│   │       │   │   ├── fa
│   │       │   │   ├── fr
│   │       │   │   ├── id
│   │       │   │   ├── pl
│   │       │   │   ├── ru
│   │       │   │   └── tr
│   │       │   ├── management
│   │       │   │   ├── __pycache__
│   │       │   │   ├── commands
│   │       │   │   └── __init__.py
│   │       │   ├── migrations
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── 0001_initial.py
│   │       │   │   ├── 0002_auto_20151217_2044.py
│   │       │   │   ├── 0003_auto_20160322_0929.py
│   │       │   │   ├── 0004_auto_20181024_1538.py
│   │       │   │   ├── 0005_remove_accessattempt_trusted.py
│   │       │   │   ├── 0006_remove_accesslog_trusted.py
│   │       │   │   ├── 0007_alter_accessattempt_unique_together.py
│   │       │   │   ├── 0008_accessfailurelog.py
│   │       │   │   ├── 0009_add_session_hash.py
│   │       │   │   └── 0010_accessattemptexpiration.py
│   │       │   ├── __init__.py
│   │       │   ├── admin.py
│   │       │   ├── apps.py
│   │       │   ├── attempts.py
│   │       │   ├── backends.py
│   │       │   ├── checks.py
│   │       │   ├── conf.py
│   │       │   ├── decorators.py
│   │       │   ├── exceptions.py
│   │       │   ├── helpers.py
│   │       │   ├── middleware.py
│   │       │   ├── models.py
│   │       │   ├── signals.py
│   │       │   └── utils.py
│   │       ├── cffi
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── _cffi_gen_src.cpython-314.pyc
│   │       │   │   ├── _imp_emulation.cpython-314.pyc
│   │       │   │   ├── _shimmed_dist_utils.cpython-314.pyc
│   │       │   │   ├── api.cpython-314.pyc
│   │       │   │   ├── backend_ctypes.cpython-314.pyc
│   │       │   │   ├── cffi_opcode.cpython-314.pyc
│   │       │   │   ├── commontypes.cpython-314.pyc
│   │       │   │   ├── cparser.cpython-314.pyc
│   │       │   │   ├── error.cpython-314.pyc
│   │       │   │   ├── ffiplatform.cpython-314.pyc
│   │       │   │   ├── gen_src.cpython-314.pyc
│   │       │   │   ├── lock.cpython-314.pyc
│   │       │   │   ├── model.cpython-314.pyc
│   │       │   │   ├── pkgconfig.cpython-314.pyc
│   │       │   │   ├── recompiler.cpython-314.pyc
│   │       │   │   ├── setuptools_ext.cpython-314.pyc
│   │       │   │   ├── vengine_cpy.cpython-314.pyc
│   │       │   │   ├── vengine_gen.cpython-314.pyc
│   │       │   │   └── verifier.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   ├── _cffi_errors.h
│   │       │   ├── _cffi_gen_src.py
│   │       │   ├── _cffi_include.h
│   │       │   ├── _embedding.h
│   │       │   ├── _imp_emulation.py
│   │       │   ├── _shimmed_dist_utils.py
│   │       │   ├── api.py
│   │       │   ├── backend_ctypes.py
│   │       │   ├── cffi_opcode.py
│   │       │   ├── commontypes.py
│   │       │   ├── cparser.py
│   │       │   ├── error.py
│   │       │   ├── ffiplatform.py
│   │       │   ├── gen_src.py
│   │       │   ├── lock.py
│   │       │   ├── model.py
│   │       │   ├── parse_c_type.h
│   │       │   ├── pkgconfig.py
│   │       │   ├── recompiler.py
│   │       │   ├── setuptools_ext.py
│   │       │   ├── vengine_cpy.py
│   │       │   ├── vengine_gen.py
│   │       │   └── verifier.py
│   │       ├── cffi-2.1.1.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── entry_points.txt
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── corsheaders
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── apps.cpython-314.pyc
│   │       │   │   ├── checks.cpython-314.pyc
│   │       │   │   ├── conf.cpython-314.pyc
│   │       │   │   ├── defaults.cpython-314.pyc
│   │       │   │   ├── middleware.cpython-314.pyc
│   │       │   │   └── signals.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   ├── apps.py
│   │       │   ├── checks.py
│   │       │   ├── conf.py
│   │       │   ├── defaults.py
│   │       │   ├── middleware.py
│   │       │   ├── py.typed
│   │       │   └── signals.py
│   │       ├── django
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── __main__.cpython-314.pyc
│   │       │   │   └── shortcuts.cpython-314.pyc
│   │       │   ├── apps
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── config.py
│   │       │   │   └── registry.py
│   │       │   ├── conf
│   │       │   │   ├── __pycache__
│   │       │   │   ├── app_template
│   │       │   │   ├── locale
│   │       │   │   ├── project_template
│   │       │   │   ├── urls
│   │       │   │   ├── __init__.py
│   │       │   │   └── global_settings.py
│   │       │   ├── contrib
│   │       │   │   ├── __pycache__
│   │       │   │   ├── admin
│   │       │   │   ├── admindocs
│   │       │   │   ├── auth
│   │       │   │   ├── contenttypes
│   │       │   │   ├── flatpages
│   │       │   │   ├── gis
│   │       │   │   ├── humanize
│   │       │   │   ├── messages
│   │       │   │   ├── postgres
│   │       │   │   ├── redirects
│   │       │   │   ├── sessions
│   │       │   │   ├── sitemaps
│   │       │   │   ├── sites
│   │       │   │   ├── staticfiles
│   │       │   │   ├── syndication
│   │       │   │   └── __init__.py
│   │       │   ├── core
│   │       │   │   ├── __pycache__
│   │       │   │   ├── cache
│   │       │   │   ├── checks
│   │       │   │   ├── files
│   │       │   │   ├── handlers
│   │       │   │   ├── mail
│   │       │   │   ├── management
│   │       │   │   ├── serializers
│   │       │   │   ├── servers
│   │       │   │   ├── __init__.py
│   │       │   │   ├── asgi.py
│   │       │   │   ├── exceptions.py
│   │       │   │   ├── paginator.py
│   │       │   │   ├── signals.py
│   │       │   │   ├── signing.py
│   │       │   │   ├── validators.py
│   │       │   │   └── wsgi.py
│   │       │   ├── db
│   │       │   │   ├── __pycache__
│   │       │   │   ├── backends
│   │       │   │   ├── migrations
│   │       │   │   ├── models
│   │       │   │   ├── __init__.py
│   │       │   │   ├── transaction.py
│   │       │   │   └── utils.py
│   │       │   ├── dispatch
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── dispatcher.py
│   │       │   │   └── license.txt
│   │       │   ├── forms
│   │       │   │   ├── __pycache__
│   │       │   │   ├── jinja2
│   │       │   │   ├── templates
│   │       │   │   ├── __init__.py
│   │       │   │   ├── boundfield.py
│   │       │   │   ├── fields.py
│   │       │   │   ├── forms.py
│   │       │   │   ├── formsets.py
│   │       │   │   ├── models.py
│   │       │   │   ├── renderers.py
│   │       │   │   ├── utils.py
│   │       │   │   └── widgets.py
│   │       │   ├── http
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── cookie.py
│   │       │   │   ├── multipartparser.py
│   │       │   │   ├── request.py
│   │       │   │   └── response.py
│   │       │   ├── middleware
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── cache.py
│   │       │   │   ├── clickjacking.py
│   │       │   │   ├── common.py
│   │       │   │   ├── csp.py
│   │       │   │   ├── csrf.py
│   │       │   │   ├── gzip.py
│   │       │   │   ├── http.py
│   │       │   │   ├── locale.py
│   │       │   │   └── security.py
│   │       │   ├── tasks
│   │       │   │   ├── __pycache__
│   │       │   │   ├── backends
│   │       │   │   ├── __init__.py
│   │       │   │   ├── base.py
│   │       │   │   ├── checks.py
│   │       │   │   ├── exceptions.py
│   │       │   │   └── signals.py
│   │       │   ├── template
│   │       │   │   ├── __pycache__
│   │       │   │   ├── backends
│   │       │   │   ├── loaders
│   │       │   │   ├── __init__.py
│   │       │   │   ├── autoreload.py
│   │       │   │   ├── base.py
│   │       │   │   ├── context_processors.py
│   │       │   │   ├── context.py
│   │       │   │   ├── defaultfilters.py
│   │       │   │   ├── defaulttags.py
│   │       │   │   ├── engine.py
│   │       │   │   ├── exceptions.py
│   │       │   │   ├── library.py
│   │       │   │   ├── loader_tags.py
│   │       │   │   ├── loader.py
│   │       │   │   ├── response.py
│   │       │   │   ├── smartif.py
│   │       │   │   └── utils.py
│   │       │   ├── templatetags
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── cache.py
│   │       │   │   ├── i18n.py
│   │       │   │   ├── l10n.py
│   │       │   │   ├── static.py
│   │       │   │   └── tz.py
│   │       │   ├── test
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── client.py
│   │       │   │   ├── html.py
│   │       │   │   ├── runner.py
│   │       │   │   ├── selenium.py
│   │       │   │   ├── signals.py
│   │       │   │   ├── testcases.py
│   │       │   │   └── utils.py
│   │       │   ├── urls
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── base.py
│   │       │   │   ├── conf.py
│   │       │   │   ├── converters.py
│   │       │   │   ├── exceptions.py
│   │       │   │   ├── resolvers.py
│   │       │   │   └── utils.py
│   │       │   ├── utils
│   │       │   │   ├── __pycache__
│   │       │   │   ├── translation
│   │       │   │   ├── __init__.py
│   │       │   │   ├── _os.py
│   │       │   │   ├── archive.py
│   │       │   │   ├── asyncio.py
│   │       │   │   ├── autoreload.py
│   │       │   │   ├── cache.py
│   │       │   │   ├── choices.py
│   │       │   │   ├── connection.py
│   │       │   │   ├── copy.py
│   │       │   │   ├── crypto.py
│   │       │   │   ├── csp.py
│   │       │   │   ├── datastructures.py
│   │       │   │   ├── dateformat.py
│   │       │   │   ├── dateparse.py
│   │       │   │   ├── dates.py
│   │       │   │   ├── deconstruct.py
│   │       │   │   ├── decorators.py
│   │       │   │   ├── deprecation.py
│   │       │   │   ├── duration.py
│   │       │   │   ├── encoding.py
│   │       │   │   ├── feedgenerator.py
│   │       │   │   ├── formats.py
│   │       │   │   ├── functional.py
│   │       │   │   ├── hashable.py
│   │       │   │   ├── html.py
│   │       │   │   ├── http.py
│   │       │   │   ├── inspect.py
│   │       │   │   ├── ipv6.py
│   │       │   │   ├── json.py
│   │       │   │   ├── log.py
│   │       │   │   ├── lorem_ipsum.py
│   │       │   │   ├── module_loading.py
│   │       │   │   ├── numberformat.py
│   │       │   │   ├── regex_helper.py
│   │       │   │   ├── safestring.py
│   │       │   │   ├── termcolors.py
│   │       │   │   ├── text.py
│   │       │   │   ├── timesince.py
│   │       │   │   ├── timezone.py
│   │       │   │   ├── tree.py
│   │       │   │   ├── version.py
│   │       │   │   └── xmlutils.py
│   │       │   ├── views
│   │       │   │   ├── __pycache__
│   │       │   │   ├── decorators
│   │       │   │   ├── generic
│   │       │   │   ├── templates
│   │       │   │   ├── __init__.py
│   │       │   │   ├── csrf.py
│   │       │   │   ├── debug.py
│   │       │   │   ├── defaults.py
│   │       │   │   ├── i18n.py
│   │       │   │   └── static.py
│   │       │   ├── __init__.py
│   │       │   ├── __main__.py
│   │       │   └── shortcuts.py
│   │       ├── django_axes-8.3.1.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── django_cors_headers-4.9.0.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── django_environ-0.14.0.dist-info
│   │       │   ├── licenses
│   │       │   │   ├── AUTHORS.rst
│   │       │   │   └── LICENSE.txt
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── django_otp
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── admin.cpython-314.pyc
│   │       │   │   ├── conf.cpython-314.pyc
│   │       │   │   ├── decorators.cpython-314.pyc
│   │       │   │   ├── forms.cpython-314.pyc
│   │       │   │   ├── middleware.cpython-314.pyc
│   │       │   │   ├── models.cpython-314.pyc
│   │       │   │   ├── oath.cpython-314.pyc
│   │       │   │   ├── qr.cpython-314.pyc
│   │       │   │   ├── test_utils.cpython-314.pyc
│   │       │   │   ├── util.cpython-314.pyc
│   │       │   │   └── views.cpython-314.pyc
│   │       │   ├── locale
│   │       │   │   ├── de
│   │       │   │   ├── es
│   │       │   │   ├── fr
│   │       │   │   ├── pt_BR
│   │       │   │   └── pt_PT
│   │       │   ├── plugins
│   │       │   │   ├── __pycache__
│   │       │   │   ├── otp_email
│   │       │   │   ├── otp_hotp
│   │       │   │   ├── otp_static
│   │       │   │   ├── otp_totp
│   │       │   │   └── __init__.py
│   │       │   ├── static
│   │       │   │   └── django_otp
│   │       │   ├── templates
│   │       │   │   └── otp
│   │       │   ├── __init__.py
│   │       │   ├── admin.py
│   │       │   ├── conf.py
│   │       │   ├── decorators.py
│   │       │   ├── forms.py
│   │       │   ├── middleware.py
│   │       │   ├── models.py
│   │       │   ├── oath.py
│   │       │   ├── qr.py
│   │       │   ├── test_utils.py
│   │       │   ├── util.py
│   │       │   └── views.py
│   │       ├── django_otp-1.7.4.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   └── WHEEL
│   │       ├── django-6.1.2.dist-info
│   │       │   ├── licenses
│   │       │   │   ├── AUTHORS
│   │       │   │   ├── LICENSE
│   │       │   │   └── LICENSE.python
│   │       │   ├── entry_points.txt
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── djangorestframework-3.18.3.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE.md
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── environ
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── compat.cpython-314.pyc
│   │       │   │   ├── environ.cpython-314.pyc
│   │       │   │   └── fileaware_mapping.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   ├── compat.py
│   │       │   ├── environ.py
│   │       │   └── fileaware_mapping.py
│   │       ├── mysqlclient-2.3.0.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── MySQLdb
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── _exceptions.cpython-314.pyc
│   │       │   │   ├── connections.cpython-314.pyc
│   │       │   │   ├── converters.cpython-314.pyc
│   │       │   │   ├── cursors.cpython-314.pyc
│   │       │   │   ├── release.cpython-314.pyc
│   │       │   │   └── times.cpython-314.pyc
│   │       │   ├── constants
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── CLIENT.py
│   │       │   │   ├── CR.py
│   │       │   │   ├── ER.py
│   │       │   │   ├── FIELD_TYPE.py
│   │       │   │   └── FLAG.py
│   │       │   ├── __init__.py
│   │       │   ├── _exceptions.py
│   │       │   ├── _mysql.c
│   │       │   ├── _mysql.cp314-win_amd64.pyd
│   │       │   ├── connections.py
│   │       │   ├── converters.py
│   │       │   ├── cursors.py
│   │       │   ├── release.py
│   │       │   └── times.py
│   │       ├── pip
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── __main__.cpython-314.pyc
│   │       │   │   └── __pip-runner__.cpython-314.pyc
│   │       │   ├── _internal
│   │       │   │   ├── __pycache__
│   │       │   │   ├── build_env
│   │       │   │   ├── cli
│   │       │   │   ├── commands
│   │       │   │   ├── distributions
│   │       │   │   ├── index
│   │       │   │   ├── locations
│   │       │   │   ├── metadata
│   │       │   │   ├── models
│   │       │   │   ├── network
│   │       │   │   ├── operations
│   │       │   │   ├── req
│   │       │   │   ├── resolution
│   │       │   │   ├── utils
│   │       │   │   ├── vcs
│   │       │   │   ├── __init__.py
│   │       │   │   ├── cache.py
│   │       │   │   ├── configuration.py
│   │       │   │   ├── exceptions.py
│   │       │   │   ├── main.py
│   │       │   │   ├── pyproject.py
│   │       │   │   ├── self_outdated_check.py
│   │       │   │   └── wheel_builder.py
│   │       │   ├── _vendor
│   │       │   │   ├── __pycache__
│   │       │   │   ├── cachecontrol
│   │       │   │   ├── certifi
│   │       │   │   ├── distlib
│   │       │   │   ├── distro
│   │       │   │   ├── idna
│   │       │   │   ├── msgpack
│   │       │   │   ├── packaging
│   │       │   │   ├── pkg_resources
│   │       │   │   ├── platformdirs
│   │       │   │   ├── pygments
│   │       │   │   ├── pyproject_hooks
│   │       │   │   ├── requests
│   │       │   │   ├── resolvelib
│   │       │   │   ├── rich
│   │       │   │   ├── tomli
│   │       │   │   ├── tomli_w
│   │       │   │   ├── truststore
│   │       │   │   ├── urllib3
│   │       │   │   ├── __init__.py
│   │       │   │   ├── bom.cdx.json
│   │       │   │   ├── README.rst
│   │       │   │   └── vendor.txt
│   │       │   ├── __init__.py
│   │       │   ├── __main__.py
│   │       │   ├── __pip-runner__.py
│   │       │   └── py.typed
│   │       ├── pip-26.2.1.dist-info
│   │       │   ├── licenses
│   │       │   │   ├── src
│   │       │   │   ├── AUTHORS.txt
│   │       │   │   └── LICENSE.txt
│   │       │   ├── entry_points.txt
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   └── WHEEL
│   │       ├── pycparser
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── _ast_gen.cpython-314.pyc
│   │       │   │   ├── ast_transforms.cpython-314.pyc
│   │       │   │   ├── c_ast.cpython-314.pyc
│   │       │   │   ├── c_generator.cpython-314.pyc
│   │       │   │   ├── c_lexer.cpython-314.pyc
│   │       │   │   └── c_parser.cpython-314.pyc
│   │       │   ├── __init__.py
│   │       │   ├── _ast_gen.py
│   │       │   ├── _c_ast.cfg
│   │       │   ├── ast_transforms.py
│   │       │   ├── c_ast.py
│   │       │   ├── c_generator.py
│   │       │   ├── c_lexer.py
│   │       │   └── c_parser.py
│   │       ├── pycparser-3.11.dist-info
│   │       │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       ├── rest_framework
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── apps.cpython-314.pyc
│   │       │   │   ├── authentication.cpython-314.pyc
│   │       │   │   ├── checks.cpython-314.pyc
│   │       │   │   ├── compat.cpython-314.pyc
│   │       │   │   ├── decorators.cpython-314.pyc
│   │       │   │   ├── deprecation.cpython-314.pyc
│   │       │   │   ├── exceptions.cpython-314.pyc
│   │       │   │   ├── fields.cpython-314.pyc
│   │       │   │   ├── filters.cpython-314.pyc
│   │       │   │   ├── generics.cpython-314.pyc
│   │       │   │   ├── metadata.cpython-314.pyc
│   │       │   │   ├── mixins.cpython-314.pyc
│   │       │   │   ├── negotiation.cpython-314.pyc
│   │       │   │   ├── pagination.cpython-314.pyc
│   │       │   │   ├── parsers.cpython-314.pyc
│   │       │   │   ├── permissions.cpython-314.pyc
│   │       │   │   ├── relations.cpython-314.pyc
│   │       │   │   ├── renderers.cpython-314.pyc
│   │       │   │   ├── request.cpython-314.pyc
│   │       │   │   ├── response.cpython-314.pyc
│   │       │   │   ├── reverse.cpython-314.pyc
│   │       │   │   ├── routers.cpython-314.pyc
│   │       │   │   ├── serializers.cpython-314.pyc
│   │       │   │   ├── settings.cpython-314.pyc
│   │       │   │   ├── status.cpython-314.pyc
│   │       │   │   ├── test.cpython-314.pyc
│   │       │   │   ├── throttling.cpython-314.pyc
│   │       │   │   ├── urlpatterns.cpython-314.pyc
│   │       │   │   ├── urls.cpython-314.pyc
│   │       │   │   ├── validators.cpython-314.pyc
│   │       │   │   ├── versioning.cpython-314.pyc
│   │       │   │   ├── views.cpython-314.pyc
│   │       │   │   └── viewsets.cpython-314.pyc
│   │       │   ├── authtoken
│   │       │   │   ├── __pycache__
│   │       │   │   ├── management
│   │       │   │   ├── migrations
│   │       │   │   ├── __init__.py
│   │       │   │   ├── admin.py
│   │       │   │   ├── apps.py
│   │       │   │   ├── models.py
│   │       │   │   ├── serializers.py
│   │       │   │   └── views.py
│   │       │   ├── locale
│   │       │   │   ├── ach
│   │       │   │   ├── ar
│   │       │   │   ├── az
│   │       │   │   ├── be
│   │       │   │   ├── bg
│   │       │   │   ├── ca
│   │       │   │   ├── ca_ES
│   │       │   │   ├── cs
│   │       │   │   ├── da
│   │       │   │   ├── de
│   │       │   │   ├── el
│   │       │   │   ├── el_GR
│   │       │   │   ├── en
│   │       │   │   ├── en_AU
│   │       │   │   ├── en_CA
│   │       │   │   ├── en_US
│   │       │   │   ├── es
│   │       │   │   ├── et
│   │       │   │   ├── fa
│   │       │   │   ├── fa_IR
│   │       │   │   ├── fi
│   │       │   │   ├── fr
│   │       │   │   ├── fr_CA
│   │       │   │   ├── gl
│   │       │   │   ├── gl_ES
│   │       │   │   ├── he_IL
│   │       │   │   ├── hu
│   │       │   │   ├── hy
│   │       │   │   ├── id
│   │       │   │   ├── it
│   │       │   │   ├── ja
│   │       │   │   ├── kk
│   │       │   │   ├── ko_KR
│   │       │   │   ├── lt
│   │       │   │   ├── lv
│   │       │   │   ├── mk
│   │       │   │   ├── nb
│   │       │   │   ├── ne_NP
│   │       │   │   ├── nl
│   │       │   │   ├── nn
│   │       │   │   ├── no
│   │       │   │   ├── pl
│   │       │   │   ├── pt
│   │       │   │   ├── pt_BR
│   │       │   │   ├── pt_PT
│   │       │   │   ├── ro
│   │       │   │   ├── ru
│   │       │   │   ├── ru_RU
│   │       │   │   ├── sk
│   │       │   │   ├── sl
│   │       │   │   ├── sv
│   │       │   │   ├── th
│   │       │   │   ├── tr
│   │       │   │   ├── tr_TR
│   │       │   │   ├── uk
│   │       │   │   ├── vi
│   │       │   │   ├── zh_CN
│   │       │   │   ├── zh_Hans
│   │       │   │   ├── zh_Hant
│   │       │   │   └── zh_TW
│   │       │   ├── management
│   │       │   │   ├── __pycache__
│   │       │   │   ├── commands
│   │       │   │   └── __init__.py
│   │       │   ├── schemas
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── generators.py
│   │       │   │   ├── inspectors.py
│   │       │   │   ├── openapi.py
│   │       │   │   ├── utils.py
│   │       │   │   └── views.py
│   │       │   ├── static
│   │       │   │   └── rest_framework
│   │       │   ├── templates
│   │       │   │   └── rest_framework
│   │       │   ├── templatetags
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   └── rest_framework.py
│   │       │   ├── utils
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── breadcrumbs.py
│   │       │   │   ├── encoders.py
│   │       │   │   ├── field_mapping.py
│   │       │   │   ├── formatting.py
│   │       │   │   ├── html.py
│   │       │   │   ├── humanize_datetime.py
│   │       │   │   ├── json.py
│   │       │   │   ├── mediatypes.py
│   │       │   │   ├── model_meta.py
│   │       │   │   ├── representation.py
│   │       │   │   ├── serializer_helpers.py
│   │       │   │   ├── timezone.py
│   │       │   │   └── urls.py
│   │       │   ├── __init__.py
│   │       │   ├── apps.py
│   │       │   ├── authentication.py
│   │       │   ├── checks.py
│   │       │   ├── compat.py
│   │       │   ├── decorators.py
│   │       │   ├── deprecation.py
│   │       │   ├── exceptions.py
│   │       │   ├── fields.py
│   │       │   ├── filters.py
│   │       │   ├── generics.py
│   │       │   ├── metadata.py
│   │       │   ├── mixins.py
│   │       │   ├── negotiation.py
│   │       │   ├── pagination.py
│   │       │   ├── parsers.py
│   │       │   ├── permissions.py
│   │       │   ├── relations.py
│   │       │   ├── renderers.py
│   │       │   ├── request.py
│   │       │   ├── response.py
│   │       │   ├── reverse.py
│   │       │   ├── routers.py
│   │       │   ├── serializers.py
│   │       │   ├── settings.py
│   │       │   ├── status.py
│   │       │   ├── test.py
│   │       │   ├── throttling.py
│   │       │   ├── urlpatterns.py
│   │       │   ├── urls.py
│   │       │   ├── validators.py
│   │       │   ├── versioning.py
│   │       │   ├── views.py
│   │       │   └── viewsets.py
│   │       ├── sqlparse
│   │       │   ├── __pycache__
│   │       │   │   ├── __init__.cpython-314.pyc
│   │       │   │   ├── __main__.cpython-314.pyc
│   │       │   │   ├── cli.cpython-314.pyc
│   │       │   │   ├── exceptions.cpython-314.pyc
│   │       │   │   ├── formatter.cpython-314.pyc
│   │       │   │   ├── keywords.cpython-314.pyc
│   │       │   │   ├── lexer.cpython-314.pyc
│   │       │   │   ├── sql.cpython-314.pyc
│   │       │   │   ├── tokens.cpython-314.pyc
│   │       │   │   └── utils.cpython-314.pyc
│   │       │   ├── engine
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── filter_stack.py
│   │       │   │   ├── grouping.py
│   │       │   │   └── statement_splitter.py
│   │       │   ├── filters
│   │       │   │   ├── __pycache__
│   │       │   │   ├── __init__.py
│   │       │   │   ├── aligned_indent.py
│   │       │   │   ├── others.py
│   │       │   │   ├── output.py
│   │       │   │   ├── reindent.py
│   │       │   │   ├── right_margin.py
│   │       │   │   └── tokens.py
│   │       │   ├── __init__.py
│   │       │   ├── __main__.py
│   │       │   ├── cli.py
│   │       │   ├── exceptions.py
│   │       │   ├── formatter.py
│   │       │   ├── keywords.py
│   │       │   ├── lexer.py
│   │       │   ├── py.typed
│   │       │   ├── sql.py
│   │       │   ├── tokens.py
│   │       │   └── utils.py
│   │       ├── sqlparse-0.6.0.dist-info
│   │       │   ├── licenses
│   │       │   │   ├── AUTHORS
│   │       │   │   └── LICENSE
│   │       │   ├── entry_points.txt
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   └── WHEEL
│   │       ├── tzdata
│   │       │   ├── __pycache__
│   │       │   │   └── __init__.cpython-314.pyc
│   │       │   ├── zoneinfo
│   │       │   │   ├── __pycache__
│   │       │   │   ├── Africa
│   │       │   │   ├── America
│   │       │   │   ├── Antarctica
│   │       │   │   ├── Arctic
│   │       │   │   ├── Asia
│   │       │   │   ├── Atlantic
│   │       │   │   ├── Australia
│   │       │   │   ├── Brazil
│   │       │   │   ├── Canada
│   │       │   │   ├── Chile
│   │       │   │   ├── Etc
│   │       │   │   ├── Europe
│   │       │   │   ├── Indian
│   │       │   │   ├── Mexico
│   │       │   │   ├── Pacific
│   │       │   │   ├── US
│   │       │   │   ├── __init__.py
│   │       │   │   ├── CET
│   │       │   │   ├── CST6CDT
│   │       │   │   ├── Cuba
│   │       │   │   ├── EET
│   │       │   │   ├── Egypt
│   │       │   │   ├── Eire
│   │       │   │   ├── EST
│   │       │   │   ├── EST5EDT
│   │       │   │   ├── Factory
│   │       │   │   ├── GB
│   │       │   │   ├── GB-Eire
│   │       │   │   ├── GMT
│   │       │   │   ├── GMT-0
│   │       │   │   ├── GMT+0
│   │       │   │   ├── GMT0
│   │       │   │   ├── Greenwich
│   │       │   │   ├── Hongkong
│   │       │   │   ├── HST
│   │       │   │   ├── Iceland
│   │       │   │   ├── Iran
│   │       │   │   ├── iso3166.tab
│   │       │   │   ├── Israel
│   │       │   │   ├── Jamaica
│   │       │   │   ├── Japan
│   │       │   │   ├── Kwajalein
│   │       │   │   ├── leapseconds
│   │       │   │   ├── Libya
│   │       │   │   ├── MET
│   │       │   │   ├── MST
│   │       │   │   ├── MST7MDT
│   │       │   │   ├── Navajo
│   │       │   │   ├── NZ
│   │       │   │   ├── NZ-CHAT
│   │       │   │   ├── Poland
│   │       │   │   ├── Portugal
│   │       │   │   ├── PRC
│   │       │   │   ├── PST8PDT
│   │       │   │   ├── ROC
│   │       │   │   ├── ROK
│   │       │   │   ├── Singapore
│   │       │   │   ├── Turkey
│   │       │   │   ├── tzdata.zi
│   │       │   │   ├── UCT
│   │       │   │   ├── Universal
│   │       │   │   ├── UTC
│   │       │   │   ├── W-SU
│   │       │   │   ├── WET
│   │       │   │   ├── zone.tab
│   │       │   │   ├── zone1970.tab
│   │       │   │   ├── zonenow.tab
│   │       │   │   └── Zulu
│   │       │   ├── __init__.py
│   │       │   └── zones
│   │       ├── tzdata-2026.5.dist-info
│   │       │   ├── licenses
│   │       │   │   ├── licenses
│   │       │   │   └── LICENSE
│   │       │   ├── INSTALLER
│   │       │   ├── METADATA
│   │       │   ├── RECORD
│   │       │   ├── REQUESTED
│   │       │   ├── top_level.txt
│   │       │   └── WHEEL
│   │       └── _cffi_backend.cp314-win_amd64.pyd
│   ├── media
│   │   ├── attachments
│   │   │   ├── 353d1f896b834321a089435516e972c5.webm
│   │   │   ├── d2a1280bcbdb414cb080519d3dad95f6.webm
│   │   │   └── eeb4eba3f28a4ca9b74ca01b23ac417d.pdf
│   │   ├── profile-pictures
│   │   │   └── 1
│   │   │       └── 324b615f04e2418499e83c34d986ddc2.jpg
│   │   └── shared_files
│   │       ├── 62b25718aaee4fa9b6f267da56921242.pdf
│   │       └── c17a47096adc49cea52decedc5cf748b.pdf
│   ├── messaging
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-314.pyc
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   ├── admin.cpython-314.pyc
│   │   │   ├── admin.cpython-315.pyc
│   │   │   ├── apps.cpython-314.pyc
│   │   │   ├── apps.cpython-315.pyc
│   │   │   ├── consumers.cpython-314.pyc
│   │   │   ├── consumers.cpython-315.pyc
│   │   │   ├── models.cpython-314.pyc
│   │   │   ├── models.cpython-315.pyc
│   │   │   ├── notification_views.cpython-314.pyc
│   │   │   ├── notification_views.cpython-315.pyc
│   │   │   ├── notifications.cpython-314.pyc
│   │   │   ├── notifications.cpython-315.pyc
│   │   │   ├── routing.cpython-314.pyc
│   │   │   ├── routing.cpython-315.pyc
│   │   │   ├── serializers.cpython-314.pyc
│   │   │   ├── serializers.cpython-315.pyc
│   │   │   ├── test_messaging.cpython-315.pyc
│   │   │   ├── tests.cpython-315.pyc
│   │   │   ├── urls.cpython-314.pyc
│   │   │   ├── urls.cpython-315.pyc
│   │   │   ├── views.cpython-314.pyc
│   │   │   └── views.cpython-315.pyc
│   │   ├── migrations
│   │   │   ├── __pycache__
│   │   │   │   ├── __init__.cpython-314.pyc
│   │   │   │   ├── __init__.cpython-315.pyc
│   │   │   │   ├── 0001_initial.cpython-314.pyc
│   │   │   │   ├── 0001_initial.cpython-315.pyc
│   │   │   │   ├── 0002_channel_alter_conversation_options_and_more.cpython-315.pyc
│   │   │   │   ├── 0002_messagereaction.cpython-315.pyc
│   │   │   │   ├── 0003_message_reply_to.cpython-315.pyc
│   │   │   │   ├── 0004_message_deleted_message_deleted_at_message_edited_and_more.cpython-315.pyc
│   │   │   │   ├── 0005_message_pinned_starredmessage.cpython-315.pyc
│   │   │   │   └── 0006_message_encrypted_body_message_encryption_key_id_and_more.cpython-315.pyc
│   │   │   ├── __init__.py
│   │   │   ├── 0001_initial.py
│   │   │   ├── 0002_messagereaction.py
│   │   │   ├── 0003_message_reply_to.py
│   │   │   ├── 0004_message_deleted_message_deleted_at_message_edited_and_more.py
│   │   │   ├── 0005_message_pinned_starredmessage.py
│   │   │   └── 0006_message_encrypted_body_message_encryption_key_id_and_more.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── consumers.py
│   │   ├── models.py
│   │   ├── notification_views.py
│   │   ├── notifications.py
│   │   ├── routing.py
│   │   ├── serializers.py
│   │   ├── test_messaging.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── notifications
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   ├── admin.cpython-315.pyc
│   │   │   ├── api_views.cpython-315.pyc
│   │   │   ├── apps.cpython-315.pyc
│   │   │   ├── models.cpython-315.pyc
│   │   │   ├── serializers.cpython-315.pyc
│   │   │   ├── services.cpython-315.pyc
│   │   │   ├── tests.cpython-315.pyc
│   │   │   └── urls.cpython-315.pyc
│   │   ├── migrations
│   │   │   ├── __pycache__
│   │   │   │   ├── __init__.cpython-315.pyc
│   │   │   │   └── 0001_initial.cpython-315.pyc
│   │   │   ├── __init__.py
│   │   │   └── 0001_initial.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── api_views.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── services.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── Scripts
│   │   ├── cffi-gen-src.exe
│   │   ├── django-admin.exe
│   │   ├── pip3.14.exe
│   │   ├── pip3.exe
│   │   └── sqlformat.exe
│   ├── security
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-315.pyc
│   │   │   └── tests.cpython-315.pyc
│   │   ├── migrations
│   │   │   ├── __pycache__
│   │   │   │   └── __init__.cpython-315.pyc
│   │   │   └── __init__.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   └── views.py
│   ├── venv
│   │   ├── Include
│   │   ├── Lib
│   │   │   └── site-packages
│   │   │       ├── __pycache__
│   │   │       │   ├── six.cpython-315.pyc
│   │   │       │   └── typing_extensions.cpython-315.pyc
│   │   │       ├── _argon2_cffi_bindings
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   └── _ffi.pyd
│   │   │       ├── allauth
│   │   │       │   ├── __pycache__
│   │   │       │   ├── account
│   │   │       │   ├── core
│   │   │       │   ├── headless
│   │   │       │   ├── idp
│   │   │       │   ├── locale
│   │   │       │   ├── mfa
│   │   │       │   ├── socialaccount
│   │   │       │   ├── templates
│   │   │       │   ├── templatetags
│   │   │       │   ├── usersessions
│   │   │       │   ├── __init__.py
│   │   │       │   ├── app_settings.py
│   │   │       │   ├── decorators.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── models.py
│   │   │       │   ├── ratelimit.py
│   │   │       │   ├── urls.py
│   │   │       │   └── utils.py
│   │   │       ├── argon2
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── _legacy.py
│   │   │       │   ├── _password_hasher.py
│   │   │       │   ├── _utils.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── low_level.py
│   │   │       │   ├── profiles.py
│   │   │       │   └── py.typed
│   │   │       ├── argon2_cffi_bindings-26.1.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── argon2_cffi-25.1.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── asgiref
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── compatibility.py
│   │   │       │   ├── current_thread_executor.py
│   │   │       │   ├── local.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── server.py
│   │   │       │   ├── sync.py
│   │   │       │   ├── testing.py
│   │   │       │   ├── timeout.py
│   │   │       │   ├── typing.py
│   │   │       │   └── wsgi.py
│   │   │       ├── asgiref-3.12.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── attr
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __init__.pyi
│   │   │       │   ├── _cmp.py
│   │   │       │   ├── _cmp.pyi
│   │   │       │   ├── _compat.py
│   │   │       │   ├── _config.py
│   │   │       │   ├── _funcs.py
│   │   │       │   ├── _make.py
│   │   │       │   ├── _next_gen.py
│   │   │       │   ├── _typing_compat.pyi
│   │   │       │   ├── _version_info.py
│   │   │       │   ├── _version_info.pyi
│   │   │       │   ├── converters.py
│   │   │       │   ├── converters.pyi
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── exceptions.pyi
│   │   │       │   ├── filters.py
│   │   │       │   ├── filters.pyi
│   │   │       │   ├── py.typed
│   │   │       │   ├── setters.py
│   │   │       │   ├── setters.pyi
│   │   │       │   ├── validators.py
│   │   │       │   └── validators.pyi
│   │   │       ├── attrs
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __init__.pyi
│   │   │       │   ├── converters.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── filters.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── setters.py
│   │   │       │   └── validators.py
│   │   │       ├── attrs-26.1.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── autobahn
│   │   │       │   ├── __pycache__
│   │   │       │   ├── asyncio
│   │   │       │   ├── nvx
│   │   │       │   ├── rawsocket
│   │   │       │   ├── test
│   │   │       │   ├── twisted
│   │   │       │   ├── wamp
│   │   │       │   ├── websocket
│   │   │       │   ├── xbr
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── _version.py
│   │   │       │   └── util.py
│   │   │       ├── autobahn-19.6.1.dist-info
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── automat
│   │   │       │   ├── __pycache__
│   │   │       │   ├── _test
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _core.py
│   │   │       │   ├── _discover.py
│   │   │       │   ├── _introspection.py
│   │   │       │   ├── _methodical.py
│   │   │       │   ├── _runtimeproto.py
│   │   │       │   ├── _typed.py
│   │   │       │   ├── _visualize.py
│   │   │       │   └── py.typed
│   │   │       ├── automat-25.4.16.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── axes
│   │   │       │   ├── __pycache__
│   │   │       │   ├── handlers
│   │   │       │   ├── locale
│   │   │       │   ├── management
│   │   │       │   ├── migrations
│   │   │       │   ├── __init__.py
│   │   │       │   ├── admin.py
│   │   │       │   ├── apps.py
│   │   │       │   ├── attempts.py
│   │   │       │   ├── backends.py
│   │   │       │   ├── checks.py
│   │   │       │   ├── conf.py
│   │   │       │   ├── decorators.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── helpers.py
│   │   │       │   ├── middleware.py
│   │   │       │   ├── models.py
│   │   │       │   ├── signals.py
│   │   │       │   └── utils.py
│   │   │       ├── cbor2
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __init__.pyi
│   │   │       │   ├── _cbor2.cp315-win_amd64.pyd
│   │   │       │   ├── py.typed
│   │   │       │   └── tool.py
│   │   │       ├── cbor2-6.1.5.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── certifi
│   │   │       │   ├── __pycache__
│   │   │       │   ├── tests
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── cacert.pem
│   │   │       │   ├── core.py
│   │   │       │   └── py.typed
│   │   │       ├── certifi-2026.10.23.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── cffi
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _cffi_errors.h
│   │   │       │   ├── _cffi_gen_src.py
│   │   │       │   ├── _cffi_include.h
│   │   │       │   ├── _embedding.h
│   │   │       │   ├── _imp_emulation.py
│   │   │       │   ├── _shimmed_dist_utils.py
│   │   │       │   ├── api.py
│   │   │       │   ├── backend_ctypes.py
│   │   │       │   ├── cffi_opcode.py
│   │   │       │   ├── commontypes.py
│   │   │       │   ├── cparser.py
│   │   │       │   ├── error.py
│   │   │       │   ├── ffiplatform.py
│   │   │       │   ├── gen_src.py
│   │   │       │   ├── lock.py
│   │   │       │   ├── model.py
│   │   │       │   ├── parse_c_type.h
│   │   │       │   ├── pkgconfig.py
│   │   │       │   ├── recompiler.py
│   │   │       │   ├── setuptools_ext.py
│   │   │       │   ├── vengine_cpy.py
│   │   │       │   ├── vengine_gen.py
│   │   │       │   └── verifier.py
│   │   │       ├── cffi-2.1.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── channels
│   │   │       │   ├── __pycache__
│   │   │       │   ├── generic
│   │   │       │   ├── management
│   │   │       │   ├── security
│   │   │       │   ├── testing
│   │   │       │   ├── __init__.py
│   │   │       │   ├── apps.py
│   │   │       │   ├── auth.py
│   │   │       │   ├── consumer.py
│   │   │       │   ├── db.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── layers.py
│   │   │       │   ├── middleware.py
│   │   │       │   ├── routing.py
│   │   │       │   ├── sessions.py
│   │   │       │   ├── utils.py
│   │   │       │   └── worker.py
│   │   │       ├── channels_redis
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── core.py
│   │   │       │   ├── pubsub.py
│   │   │       │   ├── serializers.py
│   │   │       │   └── utils.py
│   │   │       ├── channels_redis-4.3.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── channels-4.3.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── charset_normalizer
│   │   │       │   ├── __pycache__
│   │   │       │   ├── cli
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── api.py
│   │   │       │   ├── cd.cp315-win_amd64.pyd
│   │   │       │   ├── cd.py
│   │   │       │   ├── constant.py
│   │   │       │   ├── legacy.py
│   │   │       │   ├── md.cp315-win_amd64.pyd
│   │   │       │   ├── md.py
│   │   │       │   ├── models.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── utils.py
│   │   │       │   └── version.py
│   │   │       ├── charset_normalizer-3.5.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── colorama
│   │   │       │   ├── __pycache__
│   │   │       │   ├── tests
│   │   │       │   ├── __init__.py
│   │   │       │   ├── ansi.py
│   │   │       │   ├── ansitowin32.py
│   │   │       │   ├── initialise.py
│   │   │       │   ├── win32.py
│   │   │       │   └── winterm.py
│   │   │       ├── colorama-0.4.6.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── constantly
│   │   │       │   ├── __pycache__
│   │   │       │   ├── test
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _constants.py
│   │   │       │   └── _version.py
│   │   │       ├── constantly-23.10.4.dist-info
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── corsheaders
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── apps.py
│   │   │       │   ├── checks.py
│   │   │       │   ├── conf.py
│   │   │       │   ├── defaults.py
│   │   │       │   ├── middleware.py
│   │   │       │   ├── py.typed
│   │   │       │   └── signals.py
│   │   │       ├── cryptography
│   │   │       │   ├── __pycache__
│   │   │       │   ├── hazmat
│   │   │       │   ├── x509
│   │   │       │   ├── __about__.py
│   │   │       │   ├── __init__.py
│   │   │       │   ├── cobblestone.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── fernet.py
│   │   │       │   ├── py.typed
│   │   │       │   └── utils.py
│   │   │       ├── cryptography-50.0.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── sboms
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── daphne
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── access.py
│   │   │       │   ├── cli.py
│   │   │       │   ├── endpoints.py
│   │   │       │   ├── http_protocol.py
│   │   │       │   ├── server.py
│   │   │       │   ├── testing.py
│   │   │       │   ├── utils.py
│   │   │       │   └── ws_protocol.py
│   │   │       ├── daphne-2.3.0.dist-info
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── django
│   │   │       │   ├── __pycache__
│   │   │       │   ├── apps
│   │   │       │   ├── conf
│   │   │       │   ├── contrib
│   │   │       │   ├── core
│   │   │       │   ├── db
│   │   │       │   ├── dispatch
│   │   │       │   ├── forms
│   │   │       │   ├── http
│   │   │       │   ├── middleware
│   │   │       │   ├── tasks
│   │   │       │   ├── template
│   │   │       │   ├── templatetags
│   │   │       │   ├── test
│   │   │       │   ├── urls
│   │   │       │   ├── utils
│   │   │       │   ├── views
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   └── shortcuts.py
│   │   │       ├── django_allauth-65.20.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── django_axes-8.3.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── django_cors_headers-4.9.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── django_environ-0.14.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── django_otp
│   │   │       │   ├── __pycache__
│   │   │       │   ├── locale
│   │   │       │   ├── plugins
│   │   │       │   ├── static
│   │   │       │   ├── templates
│   │   │       │   ├── __init__.py
│   │   │       │   ├── admin.py
│   │   │       │   ├── conf.py
│   │   │       │   ├── decorators.py
│   │   │       │   ├── forms.py
│   │   │       │   ├── middleware.py
│   │   │       │   ├── models.py
│   │   │       │   ├── oath.py
│   │   │       │   ├── qr.py
│   │   │       │   ├── test_utils.py
│   │   │       │   ├── util.py
│   │   │       │   └── views.py
│   │   │       ├── django_otp-1.7.4.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── django-6.1.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── djangorestframework_simplejwt-5.5.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── djangorestframework-3.18.3.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── dotenv
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── cli.py
│   │   │       │   ├── ipython.py
│   │   │       │   ├── main.py
│   │   │       │   ├── parser.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── variables.py
│   │   │       │   └── version.py
│   │   │       ├── dotenv-0.9.9.dist-info
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── environ
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── compat.py
│   │   │       │   ├── environ.py
│   │   │       │   └── fileaware_mapping.py
│   │   │       ├── hyperlink
│   │   │       │   ├── __pycache__
│   │   │       │   ├── test
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _socket.py
│   │   │       │   ├── _url.py
│   │   │       │   ├── hypothesis.py
│   │   │       │   ├── idna-tables-properties.csv.gz
│   │   │       │   └── py.typed
│   │   │       ├── hyperlink-21.0.0.dist-info
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── idna
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── cli.py
│   │   │       │   ├── codec.py
│   │   │       │   ├── compat.py
│   │   │       │   ├── core.py
│   │   │       │   ├── idnadata.py
│   │   │       │   ├── intranges.py
│   │   │       │   ├── package_data.py
│   │   │       │   ├── py.typed
│   │   │       │   └── uts46data.py
│   │   │       ├── idna-3.20.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── incremental
│   │   │       │   ├── __pycache__
│   │   │       │   ├── tests
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _hatch.py
│   │   │       │   ├── _version.py
│   │   │       │   ├── py.typed
│   │   │       │   └── update.py
│   │   │       ├── incremental-24.11.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── jwt
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── algorithms.py
│   │   │       │   ├── api_jwk.py
│   │   │       │   ├── api_jws.py
│   │   │       │   ├── api_jwt.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── help.py
│   │   │       │   ├── jwk_set_cache.py
│   │   │       │   ├── jwks_client.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── types.py
│   │   │       │   ├── utils.py
│   │   │       │   └── warnings.py
│   │   │       ├── msgpack
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _cmsgpack.cp315-win_amd64.pyd
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── ext.py
│   │   │       │   └── fallback.py
│   │   │       ├── msgpack-1.2.3.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── mysqlclient-2.3.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── MySQLdb
│   │   │       │   ├── __pycache__
│   │   │       │   ├── constants
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _exceptions.py
│   │   │       │   ├── _mysql.c
│   │   │       │   ├── _mysql.cp315-win_amd64.pyd
│   │   │       │   ├── connections.py
│   │   │       │   ├── converters.py
│   │   │       │   ├── cursors.py
│   │   │       │   ├── release.py
│   │   │       │   └── times.py
│   │   │       ├── OpenSSL
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _util.py
│   │   │       │   ├── crypto.py
│   │   │       │   ├── debug.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── rand.py
│   │   │       │   ├── SSL.py
│   │   │       │   └── version.py
│   │   │       ├── packaging
│   │   │       │   ├── __pycache__
│   │   │       │   ├── licenses
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _elffile.py
│   │   │       │   ├── _manylinux.py
│   │   │       │   ├── _musllinux.py
│   │   │       │   ├── _parser.py
│   │   │       │   ├── _ranges.py
│   │   │       │   ├── _structures.py
│   │   │       │   ├── _tokenizer.py
│   │   │       │   ├── dependency_groups.py
│   │   │       │   ├── direct_url.py
│   │   │       │   ├── errors.py
│   │   │       │   ├── markers.py
│   │   │       │   ├── metadata.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── pylock.py
│   │   │       │   ├── ranges.py
│   │   │       │   ├── requirements.py
│   │   │       │   ├── specifiers.py
│   │   │       │   ├── tags.py
│   │   │       │   ├── utils.py
│   │   │       │   └── version.py
│   │   │       ├── packaging-26.3.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── PIL
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── _avif.cp315-win_amd64.pyd
│   │   │       │   ├── _avif.pyi
│   │   │       │   ├── _binary.py
│   │   │       │   ├── _deprecate.py
│   │   │       │   ├── _imaging.cp315-win_amd64.pyd
│   │   │       │   ├── _imaging.pyi
│   │   │       │   ├── _imagingcms.cp315-win_amd64.pyd
│   │   │       │   ├── _imagingcms.pyi
│   │   │       │   ├── _imagingft.cp315-win_amd64.pyd
│   │   │       │   ├── _imagingft.pyi
│   │   │       │   ├── _imagingmath.cp315-win_amd64.pyd
│   │   │       │   ├── _imagingmath.pyi
│   │   │       │   ├── _imagingmorph.cp315-win_amd64.pyd
│   │   │       │   ├── _imagingmorph.pyi
│   │   │       │   ├── _imagingtk.cp315-win_amd64.pyd
│   │   │       │   ├── _imagingtk.pyi
│   │   │       │   ├── _tkinter_finder.py
│   │   │       │   ├── _typing.py
│   │   │       │   ├── _util.py
│   │   │       │   ├── _version.py
│   │   │       │   ├── _webp.cp315-win_amd64.pyd
│   │   │       │   ├── _webp.pyi
│   │   │       │   ├── AvifImagePlugin.py
│   │   │       │   ├── BdfFontFile.py
│   │   │       │   ├── BlpImagePlugin.py
│   │   │       │   ├── BmpImagePlugin.py
│   │   │       │   ├── BufrStubImagePlugin.py
│   │   │       │   ├── ContainerIO.py
│   │   │       │   ├── CurImagePlugin.py
│   │   │       │   ├── DcxImagePlugin.py
│   │   │       │   ├── DdsImagePlugin.py
│   │   │       │   ├── EpsImagePlugin.py
│   │   │       │   ├── ExifTags.py
│   │   │       │   ├── features.py
│   │   │       │   ├── FitsImagePlugin.py
│   │   │       │   ├── FliImagePlugin.py
│   │   │       │   ├── FontFile.py
│   │   │       │   ├── FpxImagePlugin.py
│   │   │       │   ├── FtexImagePlugin.py
│   │   │       │   ├── GbrImagePlugin.py
│   │   │       │   ├── GdImageFile.py
│   │   │       │   ├── GifImagePlugin.py
│   │   │       │   ├── GimpGradientFile.py
│   │   │       │   ├── GimpPaletteFile.py
│   │   │       │   ├── GribStubImagePlugin.py
│   │   │       │   ├── Hdf5StubImagePlugin.py
│   │   │       │   ├── IcnsImagePlugin.py
│   │   │       │   ├── IcoImagePlugin.py
│   │   │       │   ├── Image.py
│   │   │       │   ├── ImageChops.py
│   │   │       │   ├── ImageCms.py
│   │   │       │   ├── ImageColor.py
│   │   │       │   ├── ImageDraw.py
│   │   │       │   ├── ImageDraw2.py
│   │   │       │   ├── ImageEnhance.py
│   │   │       │   ├── ImageFile.py
│   │   │       │   ├── ImageFilter.py
│   │   │       │   ├── ImageFont.py
│   │   │       │   ├── ImageGrab.py
│   │   │       │   ├── ImageMath.py
│   │   │       │   ├── ImageMode.py
│   │   │       │   ├── ImageMorph.py
│   │   │       │   ├── ImageOps.py
│   │   │       │   ├── ImagePalette.py
│   │   │       │   ├── ImagePath.py
│   │   │       │   ├── ImageQt.py
│   │   │       │   ├── ImageSequence.py
│   │   │       │   ├── ImageShow.py
│   │   │       │   ├── ImageStat.py
│   │   │       │   ├── ImageText.py
│   │   │       │   ├── ImageTk.py
│   │   │       │   ├── ImageTransform.py
│   │   │       │   ├── ImageWin.py
│   │   │       │   ├── ImImagePlugin.py
│   │   │       │   ├── ImtImagePlugin.py
│   │   │       │   ├── IptcImagePlugin.py
│   │   │       │   ├── Jpeg2KImagePlugin.py
│   │   │       │   ├── JpegImagePlugin.py
│   │   │       │   ├── JpegPresets.py
│   │   │       │   ├── McIdasImagePlugin.py
│   │   │       │   ├── MicImagePlugin.py
│   │   │       │   ├── MpegImagePlugin.py
│   │   │       │   ├── MpoImagePlugin.py
│   │   │       │   ├── MspImagePlugin.py
│   │   │       │   ├── PaletteFile.py
│   │   │       │   ├── PalmImagePlugin.py
│   │   │       │   ├── PcdImagePlugin.py
│   │   │       │   ├── PcfFontFile.py
│   │   │       │   ├── PcxImagePlugin.py
│   │   │       │   ├── PdfImagePlugin.py
│   │   │       │   ├── PdfParser.py
│   │   │       │   ├── PixarImagePlugin.py
│   │   │       │   ├── PngImagePlugin.py
│   │   │       │   ├── PpmImagePlugin.py
│   │   │       │   ├── PsdImagePlugin.py
│   │   │       │   ├── PSDraw.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── QoiImagePlugin.py
│   │   │       │   ├── report.py
│   │   │       │   ├── SgiImagePlugin.py
│   │   │       │   ├── SpiderImagePlugin.py
│   │   │       │   ├── SunImagePlugin.py
│   │   │       │   ├── TarIO.py
│   │   │       │   ├── TgaImagePlugin.py
│   │   │       │   ├── TiffImagePlugin.py
│   │   │       │   ├── TiffTags.py
│   │   │       │   ├── WalImageFile.py
│   │   │       │   ├── WebPImagePlugin.py
│   │   │       │   ├── WmfImagePlugin.py
│   │   │       │   ├── XbmImagePlugin.py
│   │   │       │   ├── XpmImagePlugin.py
│   │   │       │   └── XVThumbImagePlugin.py
│   │   │       ├── pillow-13.0.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── sboms
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── pip
│   │   │       │   ├── __pycache__
│   │   │       │   ├── _internal
│   │   │       │   ├── _vendor
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── __pip-runner__.py
│   │   │       │   └── py.typed
│   │   │       ├── pip-26.2.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── pyasn1
│   │   │       │   ├── __pycache__
│   │   │       │   ├── codec
│   │   │       │   ├── compat
│   │   │       │   ├── type
│   │   │       │   ├── __init__.py
│   │   │       │   ├── debug.py
│   │   │       │   └── error.py
│   │   │       ├── pyasn1_modules
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── pem.py
│   │   │       │   ├── rfc1155.py
│   │   │       │   ├── rfc1157.py
│   │   │       │   ├── rfc1901.py
│   │   │       │   ├── rfc1902.py
│   │   │       │   ├── rfc1905.py
│   │   │       │   ├── rfc2251.py
│   │   │       │   ├── rfc2314.py
│   │   │       │   ├── rfc2315.py
│   │   │       │   ├── rfc2437.py
│   │   │       │   ├── rfc2459.py
│   │   │       │   ├── rfc2511.py
│   │   │       │   ├── rfc2560.py
│   │   │       │   ├── rfc2631.py
│   │   │       │   ├── rfc2634.py
│   │   │       │   ├── rfc2876.py
│   │   │       │   ├── rfc2985.py
│   │   │       │   ├── rfc2986.py
│   │   │       │   ├── rfc3058.py
│   │   │       │   ├── rfc3114.py
│   │   │       │   ├── rfc3125.py
│   │   │       │   ├── rfc3161.py
│   │   │       │   ├── rfc3274.py
│   │   │       │   ├── rfc3279.py
│   │   │       │   ├── rfc3280.py
│   │   │       │   ├── rfc3281.py
│   │   │       │   ├── rfc3370.py
│   │   │       │   ├── rfc3412.py
│   │   │       │   ├── rfc3414.py
│   │   │       │   ├── rfc3447.py
│   │   │       │   ├── rfc3537.py
│   │   │       │   ├── rfc3560.py
│   │   │       │   ├── rfc3565.py
│   │   │       │   ├── rfc3657.py
│   │   │       │   ├── rfc3709.py
│   │   │       │   ├── rfc3739.py
│   │   │       │   ├── rfc3770.py
│   │   │       │   ├── rfc3779.py
│   │   │       │   ├── rfc3820.py
│   │   │       │   ├── rfc3852.py
│   │   │       │   ├── rfc4010.py
│   │   │       │   ├── rfc4043.py
│   │   │       │   ├── rfc4055.py
│   │   │       │   ├── rfc4073.py
│   │   │       │   ├── rfc4108.py
│   │   │       │   ├── rfc4210.py
│   │   │       │   ├── rfc4211.py
│   │   │       │   ├── rfc4334.py
│   │   │       │   ├── rfc4357.py
│   │   │       │   ├── rfc4387.py
│   │   │       │   ├── rfc4476.py
│   │   │       │   ├── rfc4490.py
│   │   │       │   ├── rfc4491.py
│   │   │       │   ├── rfc4683.py
│   │   │       │   ├── rfc4985.py
│   │   │       │   ├── rfc5035.py
│   │   │       │   ├── rfc5083.py
│   │   │       │   ├── rfc5084.py
│   │   │       │   ├── rfc5126.py
│   │   │       │   ├── rfc5208.py
│   │   │       │   ├── rfc5275.py
│   │   │       │   ├── rfc5280.py
│   │   │       │   ├── rfc5480.py
│   │   │       │   ├── rfc5636.py
│   │   │       │   ├── rfc5639.py
│   │   │       │   ├── rfc5649.py
│   │   │       │   ├── rfc5652.py
│   │   │       │   ├── rfc5697.py
│   │   │       │   ├── rfc5751.py
│   │   │       │   ├── rfc5752.py
│   │   │       │   ├── rfc5753.py
│   │   │       │   ├── rfc5755.py
│   │   │       │   ├── rfc5913.py
│   │   │       │   ├── rfc5914.py
│   │   │       │   ├── rfc5915.py
│   │   │       │   ├── rfc5916.py
│   │   │       │   ├── rfc5917.py
│   │   │       │   ├── rfc5924.py
│   │   │       │   ├── rfc5934.py
│   │   │       │   ├── rfc5940.py
│   │   │       │   ├── rfc5958.py
│   │   │       │   ├── rfc5990.py
│   │   │       │   ├── rfc6010.py
│   │   │       │   ├── rfc6019.py
│   │   │       │   ├── rfc6031.py
│   │   │       │   ├── rfc6032.py
│   │   │       │   ├── rfc6120.py
│   │   │       │   ├── rfc6170.py
│   │   │       │   ├── rfc6187.py
│   │   │       │   ├── rfc6210.py
│   │   │       │   ├── rfc6211.py
│   │   │       │   ├── rfc6402.py
│   │   │       │   ├── rfc6482.py
│   │   │       │   ├── rfc6486.py
│   │   │       │   ├── rfc6487.py
│   │   │       │   ├── rfc6664.py
│   │   │       │   ├── rfc6955.py
│   │   │       │   ├── rfc6960.py
│   │   │       │   ├── rfc7030.py
│   │   │       │   ├── rfc7191.py
│   │   │       │   ├── rfc7229.py
│   │   │       │   ├── rfc7292.py
│   │   │       │   ├── rfc7296.py
│   │   │       │   ├── rfc7508.py
│   │   │       │   ├── rfc7585.py
│   │   │       │   ├── rfc7633.py
│   │   │       │   ├── rfc7773.py
│   │   │       │   ├── rfc7894.py
│   │   │       │   ├── rfc7906.py
│   │   │       │   ├── rfc7914.py
│   │   │       │   ├── rfc8017.py
│   │   │       │   ├── rfc8018.py
│   │   │       │   ├── rfc8103.py
│   │   │       │   ├── rfc8209.py
│   │   │       │   ├── rfc8226.py
│   │   │       │   ├── rfc8358.py
│   │   │       │   ├── rfc8360.py
│   │   │       │   ├── rfc8398.py
│   │   │       │   ├── rfc8410.py
│   │   │       │   ├── rfc8418.py
│   │   │       │   ├── rfc8419.py
│   │   │       │   ├── rfc8479.py
│   │   │       │   ├── rfc8494.py
│   │   │       │   ├── rfc8520.py
│   │   │       │   ├── rfc8619.py
│   │   │       │   ├── rfc8649.py
│   │   │       │   ├── rfc8692.py
│   │   │       │   ├── rfc8696.py
│   │   │       │   ├── rfc8702.py
│   │   │       │   ├── rfc8708.py
│   │   │       │   └── rfc8769.py
│   │   │       ├── pyasn1_modules-0.4.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   ├── WHEEL
│   │   │       │   └── zip-safe
│   │   │       ├── pyasn1-0.6.4.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   ├── WHEEL
│   │   │       │   └── zip-safe
│   │   │       ├── pycparser
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _ast_gen.py
│   │   │       │   ├── _c_ast.cfg
│   │   │       │   ├── ast_transforms.py
│   │   │       │   ├── c_ast.py
│   │   │       │   ├── c_generator.py
│   │   │       │   ├── c_lexer.py
│   │   │       │   └── c_parser.py
│   │   │       ├── pycparser-3.11.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── pyjwt-2.15.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── pyopenssl-26.4.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── python_dotenv-1.2.4.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── qrcode
│   │   │       │   ├── __pycache__
│   │   │       │   ├── compat
│   │   │       │   ├── image
│   │   │       │   ├── tests
│   │   │       │   ├── __init__.py
│   │   │       │   ├── base.py
│   │   │       │   ├── console_scripts.py
│   │   │       │   ├── constants.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── LUT.py
│   │   │       │   ├── main.py
│   │   │       │   ├── release.py
│   │   │       │   └── util.py
│   │   │       ├── qrcode-8.2.dist-info
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── redis
│   │   │       │   ├── __pycache__
│   │   │       │   ├── _parsers
│   │   │       │   ├── asyncio
│   │   │       │   ├── auth
│   │   │       │   ├── commands
│   │   │       │   ├── http
│   │   │       │   ├── multidb
│   │   │       │   ├── observability
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _defaults.py
│   │   │       │   ├── _himport_exec.py
│   │   │       │   ├── background.py
│   │   │       │   ├── backoff.py
│   │   │       │   ├── cache.py
│   │   │       │   ├── client.py
│   │   │       │   ├── cluster.py
│   │   │       │   ├── connection.py
│   │   │       │   ├── crc.py
│   │   │       │   ├── credentials.py
│   │   │       │   ├── data_structure.py
│   │   │       │   ├── driver_info.py
│   │   │       │   ├── event.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── himport.py
│   │   │       │   ├── keyspace_notifications.py
│   │   │       │   ├── lock.py
│   │   │       │   ├── maint_notifications.py
│   │   │       │   ├── ocsp.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── retry.py
│   │   │       │   ├── sentinel.py
│   │   │       │   ├── typing.py
│   │   │       │   └── utils.py
│   │   │       ├── redis-8.1.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── requests
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __version__.py
│   │   │       │   ├── _internal_utils.py
│   │   │       │   ├── _types.py
│   │   │       │   ├── adapters.py
│   │   │       │   ├── api.py
│   │   │       │   ├── auth.py
│   │   │       │   ├── certs.py
│   │   │       │   ├── compat.py
│   │   │       │   ├── cookies.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── help.py
│   │   │       │   ├── hooks.py
│   │   │       │   ├── models.py
│   │   │       │   ├── packages.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── sessions.py
│   │   │       │   ├── status_codes.py
│   │   │       │   ├── structures.py
│   │   │       │   └── utils.py
│   │   │       ├── requests-2.34.2.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── rest_framework
│   │   │       │   ├── __pycache__
│   │   │       │   ├── authtoken
│   │   │       │   ├── locale
│   │   │       │   ├── management
│   │   │       │   ├── schemas
│   │   │       │   ├── static
│   │   │       │   ├── templates
│   │   │       │   ├── templatetags
│   │   │       │   ├── utils
│   │   │       │   ├── __init__.py
│   │   │       │   ├── apps.py
│   │   │       │   ├── authentication.py
│   │   │       │   ├── checks.py
│   │   │       │   ├── compat.py
│   │   │       │   ├── decorators.py
│   │   │       │   ├── deprecation.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── fields.py
│   │   │       │   ├── filters.py
│   │   │       │   ├── generics.py
│   │   │       │   ├── metadata.py
│   │   │       │   ├── mixins.py
│   │   │       │   ├── negotiation.py
│   │   │       │   ├── pagination.py
│   │   │       │   ├── parsers.py
│   │   │       │   ├── permissions.py
│   │   │       │   ├── relations.py
│   │   │       │   ├── renderers.py
│   │   │       │   ├── request.py
│   │   │       │   ├── response.py
│   │   │       │   ├── reverse.py
│   │   │       │   ├── routers.py
│   │   │       │   ├── serializers.py
│   │   │       │   ├── settings.py
│   │   │       │   ├── status.py
│   │   │       │   ├── test.py
│   │   │       │   ├── throttling.py
│   │   │       │   ├── urlpatterns.py
│   │   │       │   ├── urls.py
│   │   │       │   ├── validators.py
│   │   │       │   ├── versioning.py
│   │   │       │   ├── views.py
│   │   │       │   └── viewsets.py
│   │   │       ├── rest_framework_simplejwt
│   │   │       │   ├── __pycache__
│   │   │       │   ├── locale
│   │   │       │   ├── token_blacklist
│   │   │       │   ├── __init__.py
│   │   │       │   ├── authentication.py
│   │   │       │   ├── backends.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── models.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── serializers.py
│   │   │       │   ├── settings.py
│   │   │       │   ├── state.py
│   │   │       │   ├── tokens.py
│   │   │       │   ├── utils.py
│   │   │       │   └── views.py
│   │   │       ├── six-1.17.0.dist-info
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── LICENSE
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── sqlparse
│   │   │       │   ├── __pycache__
│   │   │       │   ├── engine
│   │   │       │   ├── filters
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── cli.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── formatter.py
│   │   │       │   ├── keywords.py
│   │   │       │   ├── lexer.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── sql.py
│   │   │       │   ├── tokens.py
│   │   │       │   └── utils.py
│   │   │       ├── sqlparse-0.6.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   └── WHEEL
│   │   │       ├── twisted
│   │   │       │   ├── __pycache__
│   │   │       │   ├── _threads
│   │   │       │   ├── application
│   │   │       │   ├── conch
│   │   │       │   ├── cred
│   │   │       │   ├── enterprise
│   │   │       │   ├── internet
│   │   │       │   ├── logger
│   │   │       │   ├── mail
│   │   │       │   ├── names
│   │   │       │   ├── newsfragments
│   │   │       │   ├── pair
│   │   │       │   ├── persisted
│   │   │       │   ├── plugins
│   │   │       │   ├── positioning
│   │   │       │   ├── protocols
│   │   │       │   ├── python
│   │   │       │   ├── runner
│   │   │       │   ├── scripts
│   │   │       │   ├── spread
│   │   │       │   ├── tap
│   │   │       │   ├── test
│   │   │       │   ├── trial
│   │   │       │   ├── web
│   │   │       │   ├── words
│   │   │       │   ├── __init__.py
│   │   │       │   ├── __main__.py
│   │   │       │   ├── _version.py
│   │   │       │   ├── copyright.py
│   │   │       │   ├── plugin.py
│   │   │       │   └── py.typed
│   │   │       ├── twisted-26.4.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── entry_points.txt
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── txaio
│   │   │       │   ├── __pycache__
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _common.py
│   │   │       │   ├── _iotype.py
│   │   │       │   ├── _unframework.py
│   │   │       │   ├── _util.py
│   │   │       │   ├── _version.py
│   │   │       │   ├── aio.py
│   │   │       │   ├── interfaces.py
│   │   │       │   ├── py.typed
│   │   │       │   ├── testutil.py
│   │   │       │   ├── tx.py
│   │   │       │   ├── with_asyncio.py
│   │   │       │   └── with_twisted.py
│   │   │       ├── txaio-26.6.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── typing_extensions-4.16.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── tzdata
│   │   │       │   ├── __pycache__
│   │   │       │   ├── zoneinfo
│   │   │       │   ├── __init__.py
│   │   │       │   └── zones
│   │   │       ├── tzdata-2026.5.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── urllib3
│   │   │       │   ├── __pycache__
│   │   │       │   ├── contrib
│   │   │       │   ├── http2
│   │   │       │   ├── util
│   │   │       │   ├── __init__.py
│   │   │       │   ├── _base_connection.py
│   │   │       │   ├── _collections.py
│   │   │       │   ├── _request_methods.py
│   │   │       │   ├── _version.py
│   │   │       │   ├── connection.py
│   │   │       │   ├── connectionpool.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── fields.py
│   │   │       │   ├── filepost.py
│   │   │       │   ├── poolmanager.py
│   │   │       │   ├── py.typed
│   │   │       │   └── response.py
│   │   │       ├── urllib3-2.8.0.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   └── WHEEL
│   │   │       ├── webauthn
│   │   │       │   ├── __pycache__
│   │   │       │   ├── authentication
│   │   │       │   ├── helpers
│   │   │       │   ├── registration
│   │   │       │   ├── __init__.py
│   │   │       │   └── py.typed
│   │   │       ├── webauthn-3.0.1.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── REQUESTED
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── zope
│   │   │       │   └── interface
│   │   │       ├── zope_interface-8.7.dist-info
│   │   │       │   ├── licenses
│   │   │       │   ├── INSTALLER
│   │   │       │   ├── METADATA
│   │   │       │   ├── RECORD
│   │   │       │   ├── top_level.txt
│   │   │       │   └── WHEEL
│   │   │       ├── _cffi_backend.cp315-win_amd64.pyd
│   │   │       ├── six.py
│   │   │       └── typing_extensions.py
│   │   ├── Scripts
│   │   │   ├── activate
│   │   │   ├── activate.bat
│   │   │   ├── activate.fish
│   │   │   ├── Activate.ps1
│   │   │   ├── automat-visualize.exe
│   │   │   ├── cbor2.exe
│   │   │   ├── cffi-gen-src.exe
│   │   │   ├── cftp.exe
│   │   │   ├── ckeygen.exe
│   │   │   ├── conch.exe
│   │   │   ├── daphne.exe
│   │   │   ├── deactivate.bat
│   │   │   ├── django-admin.exe
│   │   │   ├── dotenv.exe
│   │   │   ├── idna.exe
│   │   │   ├── incremental.exe
│   │   │   ├── mailmail.exe
│   │   │   ├── normalizer.exe
│   │   │   ├── pip.exe
│   │   │   ├── pip3.15.exe
│   │   │   ├── pip3.exe
│   │   │   ├── pyhtmlizer.exe
│   │   │   ├── python.exe
│   │   │   ├── pythonw.exe
│   │   │   ├── qr.exe
│   │   │   ├── sqlformat.exe
│   │   │   ├── tkconch.exe
│   │   │   ├── trial.exe
│   │   │   ├── twist.exe
│   │   │   ├── twistd.exe
│   │   │   └── wamp.exe
│   │   └── pyvenv.cfg
│   ├── db.sqlite3
│   ├── manage.py
│   └── requirements.txt
├── frontend
│   ├── dist
│   │   ├── assets
│   │   │   ├── index-BTJt3K3H.css
│   │   │   └── index-C3QEozaq.js
│   │   ├── favicon.svg
│   │   ├── icons.svg
│   │   └── index.html
│   ├── public
│   │   ├── favicon.svg
│   │   └── icons.svg
│   ├── src
│   │   ├── components
│   │   │   ├── Icon.jsx
│   │   │   ├── Icons.jsx
│   │   │   └── NotificationBell.jsx
│   │   ├── pages
│   │   │   ├── AdminPanels.jsx
│   │   │   ├── Analytics.jsx
│   │   │   ├── apiClient.js
│   │   │   ├── Dashboards.jsx
│   │   │   ├── Files.jsx
│   │   │   ├── ForgotPassword.jsx
│   │   │   ├── Home.jsx
│   │   │   ├── Messages.jsx
│   │   │   ├── PendingVerification.jsx
│   │   │   ├── Permissions.jsx
│   │   │   ├── ResetPassword.jsx
│   │   │   ├── Security.jsx
│   │   │   ├── Settings.jsx
│   │   │   └── VerifyEmail.jsx
│   │   ├── services
│   │   │   └── api.js
│   │   ├── utils
│   │   │   ├── e2e.js
│   │   │   └── encryption.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   └── vite.config.js
└── README.md
```

```

## Technology Stack

### Frontend

- React 19 – User interface development.
- Vite 8 – Frontend development and build tool.
- Material UI – User interface components.
- Emotion – CSS styling.
- Recharts – Data visualization.

### Backend

- Python – Backend programming language.
- Django 6.1 – Backend web framework.
- Django REST Framework – RESTful API development.
- Django Channels – WebSocket communication.
- Simple JWT – Token-based authentication.
- Django Session Authentication – Session-based authentication.
- Django Allauth – Account and OAuth authentication.
- MySQL – Relational database management system.
- Redis – Optional channel layer for WebSocket communication.

## System Requirements

### Hardware Requirements

- Computer with a modern multi-core processor.
- Minimum 4 GB RAM.
- Sufficient storage for the application and database.
- Stable internet or local network connection.

### Software Requirements

- Windows, Linux, or macOS.
- Python version supported by Django 6.1.
- Node.js version supported by Vite 8.
- npm.
- MySQL Server.
- Redis (optional for local single-process development).
- Visual Studio Code or another suitable code editor.
- Modern web browser.

## Installation and Setup

The frontend and backend must be configured and started separately.

### 1. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create your environment configuration file:

```powershell
Copy-Item .env.example .env
```

Configure the environment variables in `.env`, including:

- `DJANGO_SECRET_KEY`
- `FACE_ENCRYPTION_KEY`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

Create the MySQL database and database user, ensuring that their credentials match your environment configuration.

Generate a Fernet encryption key using:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep all secrets private. Preserve existing encryption keys when redeploying because replacing them may make previously encrypted data inaccessible.

Apply database migrations:

```powershell
python manage.py migrate
```

Check the Django configuration:

```powershell
python manage.py check
```

Start the backend development server:

```powershell
python manage.py runserver 127.0.0.1:8000
```

Backend API:

`http://127.0.0.1:8000/`

Django administration:

`http://127.0.0.1:8000/admin/`

### 2. Frontend Setup

Open another terminal and navigate to the frontend directory:

```powershell
cd frontend
```

Install the required dependencies:

```powershell
npm install
```

Start the frontend development server:

```powershell
npm run dev
```

Open the URL provided by Vite, normally:

`http://localhost:5173`

The Vite development server proxies the following requests to the backend:

- `/api`
- `/accounts`
- `/static`
- `/media`
- `/ws`

Ensure that the Django backend is running before testing API-backed frontend functionality.

## System Modules and API Endpoints

The backend provides the following API areas:

| Module | Endpoint | Description |
|---|---|---|
| Authentication | `/api/auth/` | Account registration, login and security workflows. |
| Administration | `/api/admin/` | Administrative operations. |
| Messaging | `/api/messaging/` | Conversations and messages. |
| Notifications | `/api/notifications/` | Notification inbox and preferences. |
| File Management | `/api/files/` | File operations and sharing. |
| Audit Management | `/api/audit/` | Audit records and security reporting. |
| OAuth Authentication | `/accounts/` | Django Allauth authentication routes. |

### Real-Time Communication

Django Channels provides WebSocket communication for real-time messaging.

WebSocket routes are configured through `messaging.routing` and served through the ASGI application.

Redis can be configured as the channel layer when running multiple application processes.

### Notification Management

The notification API supports:

- `GET /api/notifications/` – Retrieve notifications.
- `POST /api/notifications/read/` – Mark notifications as read.
- `GET /api/notifications/preferences/` – Retrieve notification preferences.
- `PATCH /api/notifications/preferences/` – Update notification preferences.

Security notifications remain enabled even when message and account approval notifications are disabled.

## Testing

### Backend Testing

Run the Django test suite from the backend directory:

```powershell
python manage.py test
```

### Frontend Testing

The frontend currently provides the following scripts:

```powershell
npm run lint
npm run build
npm run preview
```

There is currently no frontend test script configured in `package.json`.

## Production Deployment

Before deploying the platform:

1. Set `DJANGO_DEBUG=false`.
2. Configure a strong Django secret key.
3. Provide a valid encryption key.
4. Configure production MySQL credentials.
5. Configure allowed hosts and HTTPS origins.
6. Configure email services where required.
7. Configure Redis for multi-process WebSocket deployments.
8. Build the frontend using `npm run build`.
9. Serve the frontend production bundle using an appropriate web server.
10. Configure API, authentication, media and WebSocket routing to the backend.
11. Run the backend through a production ASGI server.
12. Configure TLS to protect network communication.

Do not use Django's development server or Vite's development server as production servers.

## Security Considerations

Security is a fundamental consideration in the development of this platform.

The system includes authentication, organizational permissions, account security workflows, file operations and audit endpoints.

Environment secrets and database credentials must never be committed to the repository.

Encryption keys must be securely managed and preserved across deployments.

Production deployments should use HTTPS, secure cookie settings, appropriate access controls and properly configured server infrastructure.

## Project Information

| Field | Details |
|---|---|
| Project Name | Secure Digital Communication Platform |
| Short Name | SecureGovComms |
| Project Domain | Security |
| Project Type | Web-Based Application |
| Frontend | React 19 |
| Backend | Django REST Framework |
| Database | MySQL |
| Communication | REST API and WebSockets |
| Academic Programme | Computer Science |

## License
This project is developed as an mini-project. Licensing and distribution terms should be established by the project owner.
