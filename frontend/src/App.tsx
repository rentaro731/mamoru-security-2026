import { useState } from "react";

import "./App.css";

import type { ExplainResponse } from "./types/explain";

import { explain } from "./api/explain";
import { Header } from "./components/Header";
import { ExplainForm } from "./components/ExplainForm";
import {ExplainResult} from "./components/ExplainResult"



function App() {

  const [result,setResult] = useState<ExplainResponse | null>(null)
  const [loading,setLoading] = useState<boolean>(false)
  const [error,setError] = useState<string | null>(null)

  const handoleExplain = async (inputText:string): Promise<void> => {
    setLoading(true)
    setError(null);
    setResult(null);

    try {
      const data = await explain({text:inputText});
      setResult(data);
    } catch { 
      setError("API通信に失敗しました");
    } finally{
      setLoading(false)
    }
  };


  return (
    <>
    <Header/>
    <main className="main">
    <ExplainForm onSubmit={handoleExplain} isLoading={loading}/>
    {error && (
      <p className="error" role="alert">{error}</p>
    )}
    <ExplainResult result={result}/>
    </main>
    </>
  );
}

export default App;