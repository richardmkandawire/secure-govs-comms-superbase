import { SvgIcon } from "@mui/material";

export function Icon({ children, ...props }) {
  return <SvgIcon {...props}>{children}</SvgIcon>;
}
