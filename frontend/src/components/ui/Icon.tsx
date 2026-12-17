import type { SVGProps } from 'react';

export type IconName =
    | 'plus'
    | 'logout'
    | 'send'
    | 'refresh'
    | 'check'
    | 'chat'
    | 'list'
    | 'chart'
    | 'arrow-left'
    | 'alert';

const PATHS: Record<IconName, string> = {
    plus: 'M12 5v14M5 12h14',
    logout: 'M15 12H4m0 0 4-4m-4 4 4 4M10 4h7a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-7',
    send: 'm4 12 16-8-6 16-2.5-6.5L4 12Z',
    refresh: 'M20 11a8 8 0 1 0-2.3 5.7M20 5v6h-6',
    check: 'm5 12 4 4L19 6',
    chat: 'M20 15a2 2 0 0 1-2 2H9l-5 3V6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v9Z',
    list: 'M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01',
    chart: 'M4 20V10m6 10V4m6 16v-7m4 7H2',
    'arrow-left': 'M19 12H5m0 0 6-6m-6 6 6 6',
    alert: 'M12 8v5m0 3h.01M10.3 3.9 2.6 17.2A2 2 0 0 0 4.3 20h15.4a2 2 0 0 0 1.7-2.8L13.7 3.9a2 2 0 0 0-3.4 0Z',
};

interface IconProps extends Omit<SVGProps<SVGSVGElement>, 'name'> {
    name: IconName;
    size?: number;
}

export function Icon({ name, size = 18, ...rest }: IconProps) {
    return (
        <svg
            {...rest}
            width={size}
            height={size}
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
            focusable="false"
        >
            <path d={PATHS[name]} />
        </svg>
    );
}
