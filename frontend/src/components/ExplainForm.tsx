import { useState } from "react"

import styles from "./css/explainForm.module.css"

type ExplainFormProps = {
    onSubmit: (text: string) => Promise<void>;
    isLoading:boolean;

}


export const ExplainForm = ({onSubmit,isLoading}:ExplainFormProps)=>{

    const [text,setText] = useState<string>("")

    const handoleSubmit =async (e:React.SubmitEvent<HTMLFormElement>): Promise<void>=>{

        e.preventDefault();
        if (!text.trim() || isLoading) return;

        await onSubmit(text)
    }

    return(
        <section className={styles.container}>
            <h2 className={styles.title}>セキュリティ診断結果を入力</h2>

            <p className={styles.description}>ZAPなどのセキュリティ診断ツールで検出された内容を貼り付けてください。</p>

            <form onSubmit={handoleSubmit}>
                <textarea className={styles.textarea} value={text} 
                onChange={(e)=>setText(e.target.value)}
                placeholder="セキュリティ診断結果を入力してください"
                aria-label="セキュリティ診断結果"/>

                <button type="submit" className={styles.button} disabled={!text.trim() || isLoading}>
                    {isLoading ? "解説中":"わかりやすく解説する"}
                </button>

            </form>
        </section>
            

    )
}