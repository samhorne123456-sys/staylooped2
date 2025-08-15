export const metadata = {
  title: 'StayLooped — Daily Email Updates',
  description: 'Subscribe with your email to get clean, legit news on your topics every morning.'
}
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (<html lang="en"><body style={{margin:0,fontFamily:'Inter, ui-sans-serif, system-ui, -apple-system'}}>{children}</body></html>)
}
