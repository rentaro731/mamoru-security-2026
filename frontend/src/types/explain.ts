export type Urgency =
  | "すぐ"
  | "近いうちに"
  | "余裕があるとき"
  | "要確認";

export type ExplainRequest = {
  text: string;
};

export type ExplainResponse = {
  symptom: string;
  if_left: string;
  urgency: Urgency;
  prescription: string;
  reminder: string;
  mode: "mock" | "model";
};