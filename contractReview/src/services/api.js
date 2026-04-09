import axios from "axios";

const apiClient = axios.create({
  baseURL: "http://localhost:8000/api/v1/contract",
  timeout: 120000,
});

export const analyzeContract = (file, standpoint) => {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("standpoint", standpoint);
  return apiClient.post("/upload", formData).then((res) => res.data.data);
};
