import type {Urgency} from ".././types/explain"

import styles from "./css/urgencyBadge.module.css"

type UrgencyProps = {
    urgency : Urgency | undefined
}

const urgencyStyles = {
    "すぐ": styles.high,
    "近いうちに": styles.medium,
    "余裕があるとき": styles.low,
    "要確認": styles.unknown
}

export const UrgencyBadge = ({urgency}:UrgencyProps)=>{

const colorClass = urgency ? urgencyStyles[urgency]: styles.default

    return(
        <span className={`${styles.urgencyBadge} ${colorClass}`}>{urgency ?? "未診断"}</span>

    )
}