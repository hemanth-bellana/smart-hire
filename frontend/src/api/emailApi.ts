
import apiClient from "./client";

export interface EmailRequest {
  recipient: string;
  subject: string;
  body: string;
}

export interface EmailResponse {
  message: string;
  recipient: string;
}

export async function sendEmail(
  emailData: EmailRequest,
): Promise<EmailResponse> {
  const response = await apiClient.post<EmailResponse>(
    "/emails/send",
    emailData,
  );

  return response.data;
}
