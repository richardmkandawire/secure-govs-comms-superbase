from django.urls import path

from .email_verification import ResendVerificationView, VerifyEmailView
from .biometric_views import BiometricTimeoutView, BiometricVerifyView
from .encryption_views import EncryptionKeyListView, EncryptionKeyRevokeView, UserPublicKeyView
from .face_views import FaceChallengeView, FaceEnrollView, FaceVerifyView
from .ip_whitelist_views import IPWhitelistDetailView, IPWhitelistListView
from .mfa_views import (
    BackupCodesRegenerateView,
    MfaRemoveView,
    MfaResetView,
    MfaStatusView,
    MfaVerifyView,
    TotpConfirmView,
    TotpSetupView,
)
from .otp_views import (
    EmailOTPSetupView,
    EmailOTPVerifyView,
    OTPChallengeView,
    SMSOTPSetupView,
    SMSOTPVerifyView,
)
from .organization_views import (
    OrganizationDetailView,
    OrganizationListView,
    OrganizationMemberDetailView,
    OrganizationMemberListView,
)
from .passkey_views import (
    PasskeyLoginOptionsView,
    PasskeyLoginVerifyView,
    PasskeyRegisterOptionsView,
    PasskeyRegisterVerifyView,
)
from .password_reset_views import PasswordResetConfirmView, PasswordResetRequestView
from .password_policy_views import PasswordPolicyView, PasswordRotationCheckView
from .permission_views import (
    MyPermissionsView,
    PermissionListView,
    RolePermissionListView,
    UserPermissionListView,
)
from .profile_views import PasswordChangeView, ProfileView
from .sensitive_mfa_views import SensitiveActionMFAView
from .session_timeout_views import OrganizationSessionTimeoutView, SessionTimeoutView
from .session_views import (
    AllSessionsView,
    SessionListView,
    SessionRevokeAllView,
    SessionRevokeView,
)
from .views import (
    CsrfView, DepartmentListView, LoginView, LogoutView, MeView, RegisterView, UserDirectoryView
)

urlpatterns = [
    path("csrf/", CsrfView.as_view()),
    path("departments/", DepartmentListView.as_view()),
    path("register/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view()),
    path("me/", MeView.as_view()),
    path("users/", UserDirectoryView.as_view()),
    path("profile/", ProfileView.as_view()),
    path("profile/password/", PasswordChangeView.as_view()),

    path("verify-email/", VerifyEmailView.as_view()),
    path("verify-email/resend/", ResendVerificationView.as_view()),

    path("password-reset/", PasswordResetRequestView.as_view()),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view()),

    path("mfa/status/", MfaStatusView.as_view()),
    path("mfa/totp/setup/", TotpSetupView.as_view()),
    path("mfa/totp/confirm/", TotpConfirmView.as_view()),
    path("mfa/verify/", MfaVerifyView.as_view()),
    path("mfa/backup-codes/regenerate/", BackupCodesRegenerateView.as_view()),
    path("mfa/reset/<int:user_id>/", MfaResetView.as_view()),
    path("mfa/remove/", MfaRemoveView.as_view()),
    path("mfa/email/setup/", EmailOTPSetupView.as_view()),
    path("mfa/email/verify/", EmailOTPVerifyView.as_view()),
    path("mfa/sms/setup/", SMSOTPSetupView.as_view()),
    path("mfa/sms/verify/", SMSOTPVerifyView.as_view()),
    path("mfa/challenge/", OTPChallengeView.as_view()),

    path("face/challenge/", FaceChallengeView.as_view()),
    path("face/enroll/", FaceEnrollView.as_view()),
    path("face/verify/", FaceVerifyView.as_view()),

    path("passkey/register/options/", PasskeyRegisterOptionsView.as_view()),
    path("passkey/register/verify/", PasskeyRegisterVerifyView.as_view()),
    path("passkey/login/options/", PasskeyLoginOptionsView.as_view()),
    path("passkey/login/verify/", PasskeyLoginVerifyView.as_view()),

    path("permissions/", PermissionListView.as_view()),
    path("permissions/roles/", RolePermissionListView.as_view()),
    path("permissions/users/", UserPermissionListView.as_view()),
    path("permissions/me/", MyPermissionsView.as_view()),
    path("security/password-policy/", PasswordPolicyView.as_view()),
    path("security/password-rotation-check/", PasswordRotationCheckView.as_view()),
    path("security/session-timeout/", SessionTimeoutView.as_view()),
    path("security/session-timeout/<int:org_id>/", OrganizationSessionTimeoutView.as_view()),

    path("sessions/", SessionListView.as_view()),
    path("sessions/revoke-all/", SessionRevokeAllView.as_view()),
    path("sessions/<int:session_id>/revoke/", SessionRevokeView.as_view()),
    path("admin/sessions/", AllSessionsView.as_view()),

    path("organizations/", OrganizationListView.as_view()),
    path("organizations/<int:org_id>/", OrganizationDetailView.as_view()),
    path("organizations/<int:org_id>/members/", OrganizationMemberListView.as_view()),
    path("organizations/<int:org_id>/members/<int:member_id>/", OrganizationMemberDetailView.as_view()),

    path("encryption/keys/", EncryptionKeyListView.as_view()),
    path("encryption/keys/<str:key_id>/revoke/", EncryptionKeyRevokeView.as_view()),
    path("encryption/keys/<int:user_id>/public/", UserPublicKeyView.as_view()),
    path("security/ip-whitelist/", IPWhitelistListView.as_view()),
    path("security/ip-whitelist/<int:whitelist_id>/", IPWhitelistDetailView.as_view()),
    path("security/biometric-timeout/", BiometricTimeoutView.as_view()),
    path("security/biometric-verify/", BiometricVerifyView.as_view()),
    path("security/sensitive-mfa/", SensitiveActionMFAView.as_view()),
]