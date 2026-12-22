package org.achievementlabs.mobile;
import org.json.*;
import java.security.*;
import java.security.interfaces.ECPublicKey;
import java.security.spec.ECGenParameterSpec;
import java.time.Instant;
import java.util.*;

/** Authentication-only event-token issuance. Never calls presence, achievements or the event collector. */
final class MobileEventTokens {
 interface Transport {
  JSONObject refresh(String token)throws Exception;
  JSONObject post(String url,JSONObject body,KeyPair proof)throws Exception;
  JSONObject connect(String authorization)throws Exception;
 }
 static final Transport LIVE=new Transport(){
  public JSONObject refresh(String token)throws Exception{return OAuth.token("grant_type=refresh_token&refresh_token="+Net.enc(token));}
  public JSONObject post(String url,JSONObject body,KeyPair proof)throws Exception{
   return proof!=null?OAuth.signed(url,body,proof):new JSONObject(Net.read(url,"POST",null,"1",body.toString(),null,1024*1024));
  }
  public JSONObject connect(String authorization)throws Exception{return Net.connect(authorization);}
 };
 static final class Failure extends Exception {Failure(String message){super(message);}}
 static JSONObject post(Transport t,String url,JSONObject body,KeyPair proof,String stage)throws Exception{
  try{return t.post(url,body,proof);}catch(Net.HttpFailure e){throw new Failure(stage+" refused (HTTP "+e.status+"). Existing event token retained.");}
  catch(Exception e){throw new Failure(stage+" could not complete. Existing event token retained.");}
 }
 /** A claim value as text. Android's org.json turns JSON null into "null" via optString, so null, missing and non-text values read as "". */
 static String text(JSONObject claim,String key){Object v=claim==null?null:claim.opt(key);if(v==null||v==JSONObject.NULL)return "";if(v instanceof String)return ((String)v).trim();if(v instanceof Number)return v.toString();return "";}
 /** Matches desktop: a missing, null or empty xid is absent; a present one must equal the account XUID. */
 static boolean xidMatches(JSONObject claim,String xuid){String xid=text(claim,"xid");return xid.isEmpty()||xid.equals(xuid);}
 static JSONObject claim(JSONObject response)throws Exception{
  JSONObject claims=response.getJSONObject("DisplayClaims");Object value=claims.get("xui");
  if(value instanceof JSONObject)return (JSONObject)value;
  JSONArray rows=(JSONArray)value;if(rows.length()!=1)throw new Failure("Ambiguous Xbox identity. Existing event token retained.");return rows.getJSONObject(0);
 }
 static String token(JSONObject response)throws Exception{Object raw=response.opt("Token");String value=raw instanceof String?(String)raw:"";if(value.isEmpty()||value.length()>131072)throw new Failure("Missing or oversized Xbox authorization.");return value;}
 static boolean eligible(JSONObject account){return account!=null&&"Microsoft browser".equals(account.optString("loginProfile"))&&OAuth.CLIENT.equals(account.optString("oauthClientId"))&&!account.optString("refreshToken").isEmpty();}
 static boolean needsRefresh(JSONObject account)throws Exception{if(account==null)return false;if(account.optString("eventToken").isEmpty())return true;String expiry=EventTokenLifetime.expiry(account);return !expiry.isEmpty()&&!Instant.parse(expiry).isAfter(Instant.now().plusSeconds(300));}
 static JSONObject xsts(Transport t,String userToken,String deviceToken,String relyingParty)throws Exception{
  return post(t,"https://xsts.auth.xboxlive.com/xsts/authorize",new JSONObject().put("RelyingParty",relyingParty).put("TokenType","JWT").put("Properties",new JSONObject().put("SandboxId","RETAIL").put("UserTokens",new JSONArray().put(userToken)).put("DeviceToken",deviceToken)),null,"Xbox XSTS authorization ("+relyingParty+")");
 }
 static JSONObject acquire(JSONObject previous,OAuth.Rotation rotation,Transport t)throws Exception{
  String refresh=previous.optString("refreshToken");if(!eligible(previous))throw new Failure("Sign in with Microsoft on this device again to use automatic event tokens. PC QR/manual and older browser sessions cannot mint one.");
  JSONObject oauth;
  try{oauth=t.refresh(refresh);}catch(Net.HttpFailure e){throw new Failure("Microsoft renewal refused (HTTP "+e.status+"). Sign in again. Existing event token retained.");}
  catch(Exception e){throw new Failure("Microsoft renewal could not complete. Existing event token retained.");}
  Object rawRefresh=oauth.opt("refresh_token");String next=rawRefresh instanceof String&&!((String)rawRefresh).isEmpty()?(String)rawRefresh:refresh;
  rotation.save(next); // Microsoft may invalidate the previous refresh token even if Xbox refuses the probe.
  Object rawAccess=oauth.opt("access_token");String access=rawAccess instanceof String?(String)rawAccess:"";if(access.isEmpty())throw new Failure("Microsoft returned no access token.");
  KeyPairGenerator gen=KeyPairGenerator.getInstance("EC");gen.initialize(new ECGenParameterSpec("secp256r1"));KeyPair key=gen.generateKeyPair();ECPublicKey pub=(ECPublicKey)key.getPublic();
  JSONObject proof=new JSONObject().put("use","sig").put("alg","ES256").put("kty","EC").put("crv","P-256").put("x",OAuth.url64(OAuth.fixed(pub.getW().getAffineX()))).put("y",OAuth.url64(OAuth.fixed(pub.getW().getAffineY())));
  // Same exchange as desktop NativeEventTokens (Xbox App iOS profile): signed device, RPS user, then XSTS per relying party.
  JSONObject device=post(t,"https://device.auth.xboxlive.com/device/authenticate",new JSONObject().put("RelyingParty","http://auth.xboxlive.com").put("TokenType","JWT").put("Properties",new JSONObject().put("AuthMethod","ProofOfPossession").put("Id","{"+UUID.randomUUID()+"}").put("DeviceType","iOS").put("Version","0.0.0").put("ProofKey",proof).put("SerialNumber","{"+UUID.randomUUID()+"}")),key,"Xbox mobile device authorization");
  String deviceToken=token(device);
  JSONObject user=post(t,"https://user.auth.xboxlive.com/user/authenticate",new JSONObject().put("RelyingParty","http://auth.xboxlive.com").put("TokenType","JWT").put("Properties",new JSONObject().put("AuthMethod","RPS").put("SiteName","user.auth.xboxlive.com").put("RpsTicket","t="+access)),null,"Xbox user authentication");
  String userToken=token(user);
  JSONObject identity=xsts(t,userToken,deviceToken,"http://xboxlive.com");
  JSONObject id=claim(identity);String hash=text(id,"uhs");if(hash.isEmpty()||hash.contains(";")||!hash.matches("\\S+"))throw new Failure("Xbox returned no user identity.");
  JSONObject verified;
  try{verified=t.connect(Core.token("XBL3.0 x="+hash+";"+token(identity),false));}
  catch(Net.HttpFailure e){throw new Failure("Xbox profile verification refused (HTTP "+e.status+"). Existing event token retained.");}
  catch(Exception e){throw new Failure("Xbox profile verification could not complete. Existing event token retained.");}
  if(!previous.getString("xuid").equals(verified.getString("xuid"))||!xidMatches(id,previous.getString("xuid")))throw new Failure("Xbox account mismatch. Existing account and event token retained.");
  JSONObject events=xsts(t,userToken,deviceToken,"http://events.xboxlive.com");
  JSONObject eventId=claim(events);String eventHash=text(eventId,"uhs");
  if(!hash.equals(eventHash))throw new Failure("Event account mismatch: the event token's user hash is "+(eventHash.isEmpty()?"missing":"different")+". Existing event token retained.");
  if(!xidMatches(eventId,previous.getString("xuid")))throw new Failure("Event account mismatch: the event token's profile ID is different. Existing event token retained.");
  Instant expiry;try{expiry=Instant.parse(events.getString("NotAfter"));}catch(Exception e){throw new Failure("Event-token expiry missing or invalid. Existing token retained.");}
  if(!expiry.isAfter(Instant.now().plusSeconds(60)))throw new Failure("Event token already expiring. Existing token retained.");
  JSONObject result=new JSONObject(previous.toString());result.put("refreshToken",next).put("authorization",verified.getString("authorization")).put("authorizationExpiresAt",identity.optString("NotAfter")).put("eventToken",Core.token("x:XBL3.0 x="+hash+";"+token(events),true)).put("eventTokenExpiresAt",expiry.toString());result.put("eventTokenExpiryHash",EventTokenLifetime.fingerprint(result.getString("eventToken")));return result;
 }
}
